"""evaluate.py + compare.py against a mock NGINX with synthetic data (no real images, no hidden set).

Run: python3 -m unittest discover -s hw/app/ai/eval -p "test_*.py"
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import random
import sys
import tempfile
import threading
import time
import unittest
import uuid
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare  # noqa: E402
import evaluate  # noqa: E402
import metrics  # noqa: E402
from rules import count_answer  # noqa: E402

TEST_NONCE = "abc123testnonce"  # synthetic test value, not a real nonce
TEST_TAG = "hw-12a-abc123"
TEST_KEY = "test-key-123"
ENV = {"NONCE": TEST_NONCE, "STUDENT_TAG": TEST_TAG, "AI_API_KEY": TEST_KEY}


def fake_boxes(name: str) -> list[dict]:
    rnd = random.Random(name)
    return [{"cls": rnd.choice(["car", "car", "car", "bus", "truck"]), "conf": round(rnd.uniform(0.10, 0.99), 4),
             "xyxy": [rnd.randint(0, 300), rnd.randint(0, 300), rnd.randint(301, 640), rnd.randint(301, 640)]}
            for _ in range(rnd.randint(0, 40))]


class MockNginx:
    """Stand-in for NGINX + upstreams: records every request, answers like serve.py."""

    def __init__(self, model="baseline", fail=(), slow=(), garbage=(), delay=0.03, slow_s=1.5):
        self.model, self.fail, self.slow, self.garbage = model, set(fail), set(slow), set(garbage)
        self.delay, self.slow_s = delay, slow_s
        self.lock = threading.Lock()
        self.posts: list[str] = []
        self.health = 0
        self.inflight = 0
        self.max_inflight = 0
        self.bad_auth = 0
        self.n = 0
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, status, body: bytes):
                with outer.lock:
                    outer.n += 1
                    port = 8101 if outer.n % 2 else 8201
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("X-Request-Id", uuid.uuid4().hex)
                self.send_header("X-Upstream", f"127.0.0.1:{port}")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path != "/health":
                    return self._send(404, b"{}")
                outer.health += 1
                self._send(200, json.dumps({"status": "ok", "model": outer.model}).encode())

            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                if self.headers.get("Authorization") != "Bearer " + TEST_KEY:
                    outer.bad_auth += 1
                    return self._send(401, b'{"error":"unauthorized"}')
                name = body.split(b'filename="', 1)[1].split(b'"', 1)[0].decode()
                stem = name.rsplit(".", 1)[0]
                with outer.lock:
                    outer.posts.append(stem)
                    outer.inflight += 1
                    outer.max_inflight = max(outer.max_inflight, outer.inflight)
                try:
                    time.sleep(outer.slow_s if stem in outer.slow else outer.delay)
                    if stem in outer.fail:
                        return self._send(500, b'{"error":"boom"}')
                    if stem in outer.garbage:
                        return self._send(200, b"<html>not json</html>")
                    raw = {"boxes": fake_boxes(stem), "conf_threshold": 0.25, "imgsz": 640}
                    self._send(200, json.dumps({"tag": TEST_TAG, "model": outer.model, "raw": raw}).encode())
                finally:
                    with outer.lock:
                        outer.inflight -= 1

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.httpd.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()


def run_cli(*args) -> tuple[int, str]:
    err = io.StringIO()
    with redirect_stderr(err), redirect_stdout(io.StringIO()):
        try:
            code = evaluate.main(list(args))
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else 2
    return code, err.getvalue()


class Base(unittest.TestCase):
    N = 30

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.results, self.hidden, self.data, self.state = root / "results", root / "hidden_eval", root / "data", root / "state"
        for d in (self.results / "train", self.results / "quality", self.hidden):
            d.mkdir(parents=True)
        rnd = random.Random(7)
        self.ids = [f"{rnd.getrandbits(32):08x}" for _ in range(self.N)]
        self.image_bytes = {}
        rows = []
        for i in self.ids:
            b = os.urandom(512)
            self.image_bytes[i] = b
            (self.hidden / f"{i}.jpg").write_bytes(b)
            rows.append({"id": i, "sha256": hashlib.sha256(b).hexdigest()})
        with open(self.hidden / "manifest.csv", "w", newline="") as f:
            w = csv.DictWriter(f, ["id", "sha256"])
            w.writeheader()
            w.writerows(rows)
        self.order = sorted(self.ids, key=lambda i: hashlib.sha256(f"{TEST_NONCE}:{i}".encode()).hexdigest())
        self.env = mock.patch.dict(os.environ, ENV)
        self.env.start()
        self.servers = []

    def tearDown(self):
        self.env.stop()
        for s in self.servers:
            s.close()
        self.tmp.cleanup()

    def server(self, **kw) -> MockNginx:
        s = MockNginx(**kw)
        self.servers.append(s)
        return s

    def hidden_run(self, srv, model, *extra):
        return run_cli("hidden", "--model", model, "--url", srv.url, "--results", str(self.results),
                       "--hidden", str(self.hidden), "--state", str(self.state), "--timeout", "1", *extra)


class HiddenRun(Base):
    def test_full_run_order_concurrency_errors(self):
        srv = self.server(fail={self.order[3]}, slow={self.order[5]}, garbage={self.order[8]})
        code, err = self.hidden_run(srv, "baseline")
        self.assertEqual(code, 0, err)
        rows = evaluate.read_jsonl(self.results / "quality" / "baseline_predictions.jsonl")
        self.assertEqual(len(rows), self.N)
        self.assertEqual(sorted(r["id"] for r in rows), sorted(self.ids))
        # one request per id, nothing resent, 4 in flight, sent in ORDER (threads may swap neighbours)
        self.assertEqual(sorted(srv.posts), sorted(self.ids))
        self.assertEqual(srv.max_inflight, 4)
        for pos, i in enumerate(srv.posts):
            self.assertLessEqual(abs(pos - self.order.index(i)), 3, "request order drifts from ORDER")
        self.assertEqual(set(srv.posts[:4]), set(self.order[:4]))
        by_id = {r["id"]: r for r in rows}
        self.assertEqual(by_id[self.order[3]]["error"], "http_500")
        self.assertEqual(by_id[self.order[3]]["status"], 500)
        self.assertEqual(by_id[self.order[5]]["error"], "timeout")
        self.assertTrue(by_id[self.order[8]]["error"].startswith("bad_response"))
        for i in (self.order[3], self.order[5], self.order[8]):
            self.assertIsNone(by_id[i]["answer"])
            self.assertEqual(by_id[i]["raw"], {})
        ok = by_id[self.order[0]]
        self.assertEqual(list(ok), ["tag", "id", "model", "request_id", "x_upstream", "t_send", "t_recv", "status",
                                    "raw", "answer", "error"])
        self.assertEqual(ok["answer"], count_answer(ok["raw"]))
        self.assertEqual(ok["tag"], TEST_TAG)
        self.assertRegex(ok["request_id"], r"^[0-9a-f]{32}$")
        self.assertIn(ok["x_upstream"], ("127.0.0.1:8101", "127.0.0.1:8201"))
        self.assertEqual(evaluate.check_file(self.results / "quality" / "baseline_predictions.jsonl", self.ids,
                                             ("baseline",), TEST_TAG, False), [])
        self.assertEqual((self.results / "quality" / "manifest.csv").read_text(), (self.hidden / "manifest.csv").read_text())
        self.assertEqual(srv.bad_auth, 0)
        self.assertGreater(srv.health, 0)

        # rerun of a complete file sends nothing
        before = len(srv.posts)
        code, _ = self.hidden_run(srv, "baseline")
        self.assertEqual(code, 0)
        self.assertEqual(len(srv.posts), before)

        # trained round: needs the cluster switched; mismatching model is refused before any POST
        code, err = self.hidden_run(srv, "trained")
        self.assertEqual(code, 2)
        self.assertIn("expected 'trained'", err)
        self.assertEqual(len(srv.posts), before)
        srv.model = "trained"
        code, err = self.hidden_run(srv, "trained")
        self.assertEqual(code, 0, err)
        trained = evaluate.read_jsonl(self.results / "quality" / "predictions.jsonl")
        self.assertEqual(len(trained), self.N)
        self.assertEqual({r["model"] for r in trained}, {"trained"})
        self.assertEqual(len(srv.posts), before + self.N)

        # secrets and hidden image bytes never land in any written file or in the log
        blobs = [p.read_bytes() for d in (self.results, self.state) for p in d.rglob("*") if p.is_file()]
        for b in blobs + [err.encode()]:
            self.assertNotIn(TEST_NONCE.encode(), b)
            self.assertNotIn(TEST_KEY.encode(), b)
            for img in list(self.image_bytes.values())[:5]:
                self.assertNotIn(img[:64], b)

    def test_trained_before_baseline_refused(self):
        srv = self.server(model="trained")
        code, err = self.hidden_run(srv, "trained")
        self.assertEqual(code, 2)
        self.assertIn("baseline is not complete", err)
        self.assertEqual(srv.posts, [])

    def test_resume_never_resends(self):
        srv = self.server()
        code, _ = self.hidden_run(srv, "baseline", "--limit", "7")
        self.assertEqual(code, 1)
        out = self.results / "quality" / "baseline_predictions.jsonl"
        self.assertEqual(len(evaluate.read_jsonl(out)), 7)
        self.assertEqual(sorted(srv.posts), sorted(self.order[:7]))
        # simulate a crash: ORDER[7] journaled as sent but no output line, plus a torn last line
        with open(self.state / "hidden.baseline.sent.jsonl", "a") as f:
            f.write(json.dumps({"id": self.order[7], "model": "baseline", "t_send": "2026-12-21T00:00:00.000Z"}) + "\n")
        with open(out, "a") as f:
            f.write('{"tag": "hw-12a-abc1')
        code, err = self.hidden_run(srv, "baseline")
        self.assertEqual(code, 0, err)
        rows = evaluate.read_jsonl(out)
        self.assertEqual(sorted(r["id"] for r in rows), sorted(self.ids))
        lost = [r for r in rows if r["id"] == self.order[7]][0]
        self.assertTrue(lost["error"].startswith("lost"))
        self.assertEqual((lost["status"], lost["answer"], lost["raw"]), (0, None, {}))
        self.assertNotIn(self.order[7], srv.posts)
        self.assertEqual(sorted(srv.posts), sorted(self.order[:7] + self.order[8:]))
        self.assertEqual(len(srv.posts), len(set(srv.posts)))

    def test_upstream_port_refused(self):
        code, err = run_cli("hidden", "--model", "baseline", "--url", "http://127.0.0.1:8101",
                            "--results", str(self.results), "--hidden", str(self.hidden), "--state", str(self.state))
        self.assertEqual(code, 2)
        self.assertIn("through NGINX", err)

    def test_tag_must_match_nonce(self):
        with mock.patch.dict(os.environ, {"STUDENT_TAG": "hw-12a-zzzzzz"}):
            code, err = self.hidden_run(self.server(), "baseline")
        self.assertEqual(code, 2)
        self.assertNotIn(TEST_NONCE, err)

    def test_order_csv(self):
        out = self.state / "order.csv"
        code, err = run_cli("order", "--hidden", str(self.hidden), "--results", str(self.results), "--out", str(out))
        self.assertEqual(code, 0, err)
        with open(out, newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([r["id"] for r in rows], self.order)
        code, err = run_cli("order", "--hidden", str(self.hidden), "--results", str(self.results),
                            "--out", str(self.results / "order.csv"))
        self.assertEqual(code, 2)


class ValidationAndCompare(Base):
    N = 24

    def setUp(self):
        super().setUp()
        imgs = self.data / "images" / "val"
        imgs.mkdir(parents=True)
        split, counts = {"train": [], "val": []}, []
        for n in range(self.N):
            vid = f"val-{n:05d}"
            b = os.urandom(256)
            (imgs / f"{vid}.jpg").write_bytes(b)
            sha = hashlib.sha256(b).hexdigest()
            split["val"].append({"id": vid, "sha256": sha})
            # truth near the model's answer so both agreements and mistakes occur
            ans = count_answer({"boxes": fake_boxes(f"{vid}"), "conf_threshold": 0.25})
            rnd = random.Random(n)
            truth = {c: max(0, v + rnd.choice([-2, -1, 0, 0, 0, 1])) for c, v in ans.items()}
            counts.append({"split": "val", "id": vid, "file": f"images/val/{vid}.jpg", "sha256": sha,
                           "width": 640, "height": 640, **truth})
        (self.results / "train" / "split.json").write_text(json.dumps(split))
        (self.data / "counts.jsonl").write_text("".join(json.dumps(c) + "\n" for c in counts))

    def val_run(self, srv, model):
        return run_cli("val", "--model", model, "--url", srv.url, "--results", str(self.results),
                       "--data", str(self.data), "--state", str(self.state), "--timeout", "5")

    def test_val_then_compare(self):
        srv = self.server(fail={"val-00004"})
        code, err = self.val_run(srv, "trained")
        self.assertEqual(code, 2)
        self.assertIn("baseline is not complete", err)
        code, err = self.val_run(srv, "baseline")
        self.assertEqual(code, 0, err)
        srv.model = "trained"
        srv.fail = set()
        code, err = self.val_run(srv, "trained")
        self.assertEqual(code, 0, err)
        path = self.results / "train" / "val_predictions.jsonl"
        rows = evaluate.read_jsonl(path)
        self.assertEqual(len(rows), 2 * self.N)
        self.assertTrue(all("truth" in r for r in rows))
        self.assertEqual(list(rows[0])[-2:], ["truth", "error"])
        ids = [f"val-{n:05d}" for n in range(self.N)]
        self.assertEqual(evaluate.check_file(path, ids, ("baseline", "trained"), TEST_TAG, True), [])
        self.assertIn("validation trained: status_agreement", err)

        numbers = compare.validation(self.results)
        for m in ("baseline", "trained"):
            rs = [r for r in rows if r["model"] == m]
            self.assertEqual(numbers[m]["status_agreement"], metrics.summarize(rs)["status_agreement"])
            self.assertEqual(numbers[m]["wape_truck"], metrics.summarize(rs)["wape_truck"])
        self.assertEqual(numbers["baseline"]["errors"], 1)
        self.assertEqual(numbers["trained"]["errors"], 0)
        self.assertAlmostEqual(numbers["delta_status_agreement"],
                               numbers["trained"]["status_agreement"] - numbers["baseline"]["status_agreement"], 6)
        grp = {g["group"]: g for g in numbers["baseline"]["error_groups"]}
        self.assertEqual(grp["null_answer"]["example_ids"], ["val-00004"])
        self.assertTrue(all(len(g["example_ids"]) <= 10 for g in numbers["trained"]["error_groups"]))

        md_out, js_out = self.state / "compare.md", self.state / "compare.json"
        with redirect_stdout(io.StringIO()):
            self.assertEqual(compare.main(["--results", str(self.results), "--md-out", str(md_out),
                                           "--json-out", str(js_out)]), 0)
        md = md_out.read_text()
        self.assertIn(metrics.fmt1(numbers["trained"]["status_agreement"]), md)
        self.assertIn("error groups", md)
        self.assertEqual(json.loads(js_out.read_text())["validation"]["trained"]["n"], self.N)

    def test_compare_hidden_section(self):
        srv = self.server()
        self.assertEqual(self.hidden_run(srv, "baseline")[0], 0)
        srv.model = "trained"
        self.assertEqual(self.hidden_run(srv, "trained")[0], 0)
        hid = compare.hidden(self.results)
        self.assertEqual(hid["trained"]["lines"], len(self.ids))
        self.assertEqual(hid["disagree_baseline_trained"]["count"], 0)  # mock answers the same for both
        self.assertTrue(hid["same_settings_both_rounds"])
        self.assertEqual(sum(hid["trained"]["upstreams"].values()), len(self.ids))
        self.assertIsInstance(hid["trained"]["review_candidates"], list)

    def test_near_flip(self):
        raw = {"conf_threshold": 0.25, "boxes": [{"cls": "car", "conf": 0.9}] * 15 + [{"cls": "car", "conf": 0.22}]}
        self.assertTrue(compare.near_flip(raw))  # 15 vs 16 cars crosses T = 16
        raw = {"conf_threshold": 0.25, "boxes": [{"cls": "car", "conf": 0.9}] * 5 + [{"cls": "car", "conf": 0.22}]}
        self.assertFalse(compare.near_flip(raw))


if __name__ == "__main__":
    unittest.main()
