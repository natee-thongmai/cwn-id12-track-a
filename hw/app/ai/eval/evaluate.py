#!/usr/bin/env python3
"""RoadCount quality evaluation through NGINX (phase `eval`, EVIDENCE-AND-SERVING.md + CONTRACT §6.1).

Subcommands
  val     validation (results/train/split.json + $HW_DATA/counts.jsonl) -> results/train/val_predictions.jsonl
          (baseline and trained lines in one file, each with `truth`)
  hidden  hidden_eval/ in ORDER -> results/quality/baseline_predictions.jsonl (--model baseline)
          or results/quality/predictions.jsonl (--model trained); copies manifest.csv to results/quality/
  order   write the ORDER as an id,path CSV for loadgen (paths only, outside results/)
  check   validate a predictions file: schema, completeness, no duplicates, answer == count_answer(raw)

Rules that this script enforces
  * every request goes to http://127.0.0.1:8080 (NGINX) -- upstream ports 81xx/82xx are refused
  * 1 request per id, 4 in flight, taken strictly in ORDER = sorted(ids, sha256(f"{NONCE}:{id}"))
  * baseline before trained (the trained run refuses to start until the baseline file is complete)
  * a failed item (HTTP != 200, > 60 s, unparsable reply) is written with `error`, `answer: null`, `raw: {}`
    and is never sent again; nothing is dropped
  * resume: before an id is sent it is journaled under $HW_EVAL_STATE (default <HW_RESULTS>/../eval-state).
    A rerun skips ids already in the output, and an id that was journaled but has no output line (crash
    while in flight) gets an error line instead of a second request
  * hidden images are opened only to build the multipart body sent to NGINX: they are not decoded,
    hashed, copied, logged or written anywhere
  * NONCE, STUDENT_TAG and AI_API_KEY come from the environment only; NONCE and the key are never printed

Typical run on the rented machine (cluster restarted with MODEL_KIND between the two models):
  MODEL_KIND=baseline ./start_cluster.sh c3   ->  evaluate.py val --model baseline && evaluate.py hidden --model baseline
  MODEL_KIND=trained  ./start_cluster.sh c3   ->  evaluate.py val --model trained  && evaluate.py hidden --model trained
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import http.client
import io
import json
import mimetypes
import os
import re
import socket
import sys
import threading
import time
import urllib.parse
import uuid
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rules import CLASSES, count_answer  # noqa: E402
import metrics  # noqa: E402

DEFAULT_URL = "http://127.0.0.1:8080"
CONCURRENCY = 4
TIMEOUT_S = 60.0
MODELS = ("baseline", "trained")
TAG_RE = re.compile(r"^hw-12a-[a-z0-9]{6}$")
ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
HIDDEN_OUT = {"baseline": "baseline_predictions.jsonl", "trained": "predictions.jsonl"}
FIELDS = ("tag", "id", "model", "request_id", "x_upstream", "t_send", "t_recv", "status", "raw", "answer",
          "truth", "error")


# ----------------------------------------------------------------------------- small helpers

def info(msg: str) -> None:
    print(f"[evaluate] {msg}", file=sys.stderr, flush=True)


def die(msg: str, code: int = 2):
    print(f"[evaluate] ERROR: {msg}", file=sys.stderr, flush=True)
    raise SystemExit(code)


def utc_iso(t: float | None = None) -> str:
    t = time.time() if t is None else t
    return datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def read_jsonl(path: Path, repair_tail: bool = False) -> list[dict]:
    """Rows of a JSONL file. A torn last line (crash mid-write) is cut off when repair_tail is set."""
    if not path.exists():
        return []
    data = path.read_bytes()
    if data and not data.endswith(b"\n"):
        if not repair_tail:
            die(f"{path} ends with an incomplete line")
        cut = data.rfind(b"\n") + 1
        info(f"WARNING: {path.name}: dropping a torn last line ({len(data) - cut} bytes) left by a crash")
        with open(path, "r+b") as f:
            f.truncate(cut)
        data = data[:cut]
    rows = []
    for n, line in enumerate(data.decode("utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                die(f"{path}:{n} is not valid JSON")
    return rows


def default_results() -> Path:
    return Path(os.environ.get("HW_RESULTS", "/root/hw/results")).expanduser()


def default_data() -> Path:
    return Path(os.environ.get("HW_DATA", "~/hw/data/roadcount")).expanduser()


def default_hidden() -> Path:
    return Path(os.environ.get("HW_HIDDEN", "~/hw/hidden_eval")).expanduser()


def default_state(results: Path) -> Path:
    env = os.environ.get("HW_EVAL_STATE")
    return Path(env).expanduser() if env else results.parent / "eval-state"


# ----------------------------------------------------------------------------- identity + ORDER

def identity(need_nonce: bool) -> tuple[str, str]:
    """(tag, nonce) from the environment. Messages never contain the NONCE value."""
    nonce = os.environ.get("NONCE", "").strip()
    tag = os.environ.get("STUDENT_TAG", "").strip()
    if not TAG_RE.match(tag):
        die("STUDENT_TAG must match ^hw-12a-[a-z0-9]{6}$")
    if nonce and tag != "hw-12a-" + nonce[:6]:
        die("STUDENT_TAG is not 'hw-12a-' + the first 6 characters of NONCE")
    if need_nonce and not nonce:
        die("NONCE is not set (needed to compute ORDER)")
    return tag, nonce


def order_ids(ids: list[str], nonce: str) -> list[str]:
    return sorted(ids, key=lambda i: hashlib.sha256(f"{nonce}:{i}".encode()).hexdigest())


def read_manifest(path: Path) -> list[str]:
    if not path.is_file():
        die(f"manifest not found: {path}")
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or "id" not in reader.fieldnames or "sha256" not in reader.fieldnames:
            die(f"{path.name} must have columns id,sha256")
        ids = [(row.get("id") or "").strip() for row in reader]
    if not ids or any(not i for i in ids):
        die(f"{path.name} has empty ids")
    if len(set(ids)) != len(ids):
        die(f"{path.name} has duplicate ids")
    bad = [i for i in ids if not ID_RE.match(i)]
    if bad:
        die(f"{path.name} has ids with unexpected characters (first: {bad[0]!r})")
    return ids


def hidden_files(hidden_dir: Path, ids: list[str]) -> dict[str, Path]:
    """id -> file path, matched by file name stem. Only names are listed; contents are not touched."""
    by_stem: dict[str, list[Path]] = {}
    for p in hidden_dir.iterdir():
        if p.is_file() and p.name != "manifest.csv":
            by_stem.setdefault(p.stem, []).append(p)
    found, missing = {}, []
    for i in ids:
        cands = by_stem.get(i, [])
        if len(cands) > 1:
            die(f"more than one input file for id {i}: {[c.name for c in cands]}")
        if cands:
            found[i] = cands[0]
        else:
            missing.append(i)
    if missing:
        die(f"{len(missing)} manifest ids have no input file in {hidden_dir} (first: {missing[0]})")
    return found


def check_url(url: str) -> urllib.parse.SplitResult:
    u = urllib.parse.urlsplit(url)
    if u.scheme != "http" or u.hostname not in ("127.0.0.1", "localhost") or not u.port:
        die("--url must be http://127.0.0.1:<port> (NGINX on the rented machine)")
    if 8100 <= u.port <= 8299:
        die("ports 81xx/82xx are upstreams: evaluation must go through NGINX (8080)")
    if url.rstrip("/") != DEFAULT_URL:
        info(f"WARNING: --url is not {DEFAULT_URL} (only acceptable for tests against a mock)")
    return u


# ----------------------------------------------------------------------------- HTTP

def _headers(key: str | None, extra: dict | None = None) -> dict:
    h = dict(extra or {})
    if key:
        h["Authorization"] = "Bearer " + key
    return h


def preflight(u, key: str | None, model: str, probes: int, timeout: float) -> None:
    """GET /health through NGINX a few times: every upstream reached must report the expected model."""
    seen = {}
    for _ in range(probes):
        conn = http.client.HTTPConnection(u.hostname, u.port, timeout=min(timeout, 10))
        try:
            conn.request("GET", u.path.rstrip("/") + "/health", headers=_headers(key))
            resp = conn.getresponse()
            body = resp.read()
            ups = resp.getheader("X-Upstream")
        except (OSError, http.client.HTTPException) as e:
            die(f"preflight: NGINX not reachable at {u.hostname}:{u.port} ({type(e).__name__})")
        finally:
            conn.close()
        if resp.status != 200:
            die(f"preflight: GET /health returned HTTP {resp.status} (wrong AI_API_KEY? use --no-preflight "
                "only if the upstream has no /health)")
        try:
            got = json.loads(body).get("model")
        except (ValueError, AttributeError):
            got = None
        seen[ups] = got
        if got != model:
            die(f"preflight: upstream {ups} serves model {got!r}, expected {model!r} "
                "(restart the cluster with MODEL_KIND first)")
    info(f"preflight ok: {len(seen)} upstream(s) report model={model}")


def _validate_raw(obj) -> dict:
    if not isinstance(obj, dict) or not isinstance(obj.get("raw"), dict):
        raise ValueError("no raw object")
    raw = obj["raw"]
    boxes, thr, imgsz = raw.get("boxes"), raw.get("conf_threshold"), raw.get("imgsz")
    if not isinstance(boxes, list):
        raise ValueError("raw.boxes is not a list")
    if isinstance(thr, bool) or not isinstance(thr, (int, float)) or not 0.10 <= thr <= 0.90:
        raise ValueError("raw.conf_threshold outside 0.10-0.90")
    if isinstance(imgsz, bool) or not isinstance(imgsz, int):
        raise ValueError("raw.imgsz is not an integer")
    for b in boxes:
        if not isinstance(b, dict) or b.get("cls") not in CLASSES:
            raise ValueError("box cls not car/bus/truck")
        c = b.get("conf")
        if isinstance(c, bool) or not isinstance(c, (int, float)) or not 0 <= c <= 1:
            raise ValueError("box conf outside 0-1")
        xy = b.get("xyxy")
        if not (isinstance(xy, list) and len(xy) == 4 and all(isinstance(v, int) and not isinstance(v, bool)
                                                              for v in xy)):
            raise ValueError("box xyxy is not 4 integers")
    return raw


def send_one(u, key: str | None, path: Path, model: str, timeout: float) -> dict:
    """POST /predict with one image. Returns the network part of a prediction line."""
    boundary = "----hw" + uuid.uuid4().hex
    ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
                f"Content-Type: {ctype}\r\n\r\n").encode() + f.read() + f"\r\n--{boundary}--\r\n".encode()
    headers = _headers(key, {"Content-Type": "multipart/form-data; boundary=" + boundary,
                             "Content-Length": str(len(body))})
    rec = {"request_id": None, "x_upstream": None, "status": 0, "raw": {}, "answer": None, "error": None}
    conn = http.client.HTTPConnection(u.hostname, u.port, timeout=timeout)
    t0 = time.time()
    rec["t_send"] = utc_iso(t0)
    data = None
    try:
        conn.request("POST", u.path.rstrip("/") + "/predict", body=body, headers=headers)
        del body
        resp = conn.getresponse()
        rec["status"] = resp.status
        rec["request_id"] = resp.getheader("X-Request-Id")
        rec["x_upstream"] = resp.getheader("X-Upstream")
        data = resp.read()
    except (socket.timeout, TimeoutError):
        rec["error"] = "timeout"
    except (OSError, http.client.HTTPException) as e:
        rec["error"] = f"connect: {type(e).__name__}: {e}"[:200]
    finally:
        conn.close()
        t1 = time.time()
        rec["t_recv"] = utc_iso(t1)
    if rec["error"] is None:
        if t1 - t0 > timeout:
            rec["error"] = "timeout"
        elif rec["status"] != 200:
            rec["error"] = f"http_{rec['status']}"
        else:
            try:
                obj = json.loads(data)
                raw = _validate_raw(obj)
                got = obj.get("model")
                if got is not None and got != model:
                    raise ValueError(f"model {got!r} != {model!r}")
                rec["raw"], rec["answer"] = raw, count_answer(raw)
            except (ValueError, TypeError, UnicodeDecodeError) as e:
                rec["error"] = f"bad_response: {e}"[:200]
    if rec["error"] is not None:
        rec["raw"], rec["answer"] = {}, None
    return rec


# ----------------------------------------------------------------------------- the one-shot runner

class Runner:
    """Sends `items` (already in ORDER) once each, CONCURRENCY in flight, appending one line per id."""

    def __init__(self, *, items, out: Path, journal: Path, model: str, tag: str, url, key, timeout: float,
                 concurrency: int, limit: int | None):
        self.items, self.out, self.journal, self.model, self.tag = items, out, journal, model, tag
        self.u, self.key, self.timeout, self.concurrency, self.limit = url, key, timeout, concurrency, limit
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.written = 0
        self.errors = 0

    def _line(self, item: dict, net: dict) -> dict:
        rec = {"tag": self.tag, "id": item["id"], "model": self.model, **net}
        if item.get("truth") is not None:
            rec["truth"] = item["truth"]
        return {k: rec[k] for k in FIELDS if k in rec}

    def _emit(self, fh, rec: dict) -> None:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
        self.written += 1
        self.errors += rec["error"] is not None

    def plan(self) -> tuple[list[dict], list[dict]]:
        """(lost, pending): journaled-but-unrecorded items (in ORDER) and items never sent (in ORDER)."""
        rows = [r for r in read_jsonl(self.out, repair_tail=True) if r.get("model") == self.model]
        done = [r["id"] for r in rows]
        if len(set(done)) != len(done):
            die(f"{self.out.name} already has duplicate {self.model} ids: refusing to continue")
        wanted = {it["id"] for it in self.items}
        extra = set(done) - wanted
        if extra:
            die(f"{self.out.name} has {self.model} ids outside this dataset (first: {sorted(extra)[0]})")
        sent = {r["id"]: r for r in read_jsonl(self.journal, repair_tail=True) if r.get("model") == self.model}
        done_set = set(done)
        lost = [dict(it, t_send=sent[it["id"]]["t_send"]) for it in self.items
                if it["id"] in sent and it["id"] not in done_set]
        pending = [it for it in self.items if it["id"] not in sent and it["id"] not in done_set]
        return lost, pending

    def run(self) -> dict:
        lost, pending = self.plan()
        total = len(self.items)
        self.out.parent.mkdir(parents=True, exist_ok=True)
        self.journal.parent.mkdir(parents=True, exist_ok=True)
        with open(self.out, "a", encoding="utf-8", newline="\n") as out, \
                open(self.journal, "a", encoding="utf-8", newline="\n") as jr:
            for it in lost:  # sent before a crash, reply never recorded: record the loss, never resend
                self._emit(out, self._line(it, {"request_id": None, "x_upstream": None, "t_send": it["t_send"],
                                                "t_recv": utc_iso(), "status": 0, "raw": {}, "answer": None,
                                                "error": "lost: run interrupted after sending; not resent"}))
            if lost:
                info(f"recorded {len(lost)} item(s) lost in flight by an earlier run as errors (not resent)")
            queue = pending[: self.limit] if self.limit is not None else list(pending)
            info(f"{self.model}: {total} items · {total - len(pending) - len(lost)} already done · "
                 f"sending {len(queue)} now (concurrency {self.concurrency})")
            qi = [0]
            t_start = time.time()

            def worker():
                while not self.stop.is_set():
                    with self.lock:  # take + journal under one lock: journal order == send order == ORDER
                        if qi[0] >= len(queue):
                            return
                        it = queue[qi[0]]
                        qi[0] += 1
                        jr.write(json.dumps({"id": it["id"], "model": self.model, "t_send": utc_iso()}) + "\n")
                        jr.flush()
                        os.fsync(jr.fileno())
                    try:
                        net = send_one(self.u, self.key, it["path"], self.model, self.timeout)
                    except Exception as e:  # keep the line even for unexpected local failures
                        now = utc_iso()
                        net = {"request_id": None, "x_upstream": None, "t_send": now, "t_recv": now, "status": 0,
                               "raw": {}, "answer": None, "error": f"client: {type(e).__name__}"}
                    with self.lock:
                        self._emit(out, self._line(it, net))
                        n = self.written
                    if n % 25 == 0 or n == len(queue) + len(lost):
                        info(f"{self.model}: {n}/{len(queue) + len(lost)} written this run · errors {self.errors}")

            threads = [threading.Thread(target=worker, daemon=True) for _ in range(self.concurrency)]
            for t in threads:
                t.start()
            try:
                while any(t.is_alive() for t in threads):
                    for t in threads:
                        t.join(0.2)
            except KeyboardInterrupt:
                info("interrupted: finishing requests in flight, nothing new is sent")
                self.stop.set()
                for t in threads:
                    t.join()
            elapsed = time.time() - t_start
        rows = [r for r in read_jsonl(self.out) if r.get("model") == self.model]
        return {"model": self.model, "total": total, "recorded": len(rows),
                "complete": len(rows) == total, "errors": sum(1 for r in rows if r.get("error") is not None),
                "sent_this_run": qi[0], "seconds_this_run": round(elapsed, 1), "upstreams": upstream_share(rows),
                "conf_threshold": sorted({r["raw"]["conf_threshold"] for r in rows if r.get("raw")}),
                "imgsz": sorted({r["raw"]["imgsz"] for r in rows if r.get("raw")})}


def upstream_share(rows: list[dict]) -> dict:
    """Requests per GPU group, judged by the last address in X-Upstream (81xx = GPU 0, 82xx = GPU 1)."""
    groups = {"gpu0_81xx": 0, "gpu1_82xx": 0, "other": 0}
    for r in rows:
        last = (r.get("x_upstream") or "").split(",")[-1].strip()
        port = last.rsplit(":", 1)[-1] if ":" in last else ""
        key = "gpu0_81xx" if port.startswith("81") else "gpu1_82xx" if port.startswith("82") else "other"
        groups[key] += 1
    return groups


def report(summary: dict, state: Path, name: str) -> int:
    write_atomic(state / f"{name}.{summary['model']}.summary.json", json.dumps(summary, indent=2) + "\n")
    info(json.dumps(summary, ensure_ascii=False))
    n = summary["recorded"]
    if n and summary["upstreams"]["gpu0_81xx"] * 5 < n or n and summary["upstreams"]["gpu1_82xx"] * 5 < n:
        info("WARNING: one GPU group answered < 20% of the requests (K8)")
    if len(summary["conf_threshold"]) > 1 or len(summary["imgsz"]) > 1:
        info("WARNING: more than one conf_threshold/imgsz in one run")
    if not summary["complete"]:
        info("NOT COMPLETE: rerun the same command to continue (already-sent ids are never resent)")
        return 1
    return 0


def require_baseline_done(path: Path, ids: list[str], allow: bool) -> None:
    have = {r["id"] for r in read_jsonl(path) if r.get("model") == "baseline"} if path.exists() else set()
    missing = [i for i in ids if i not in have]
    if missing and not allow:
        die(f"baseline is not complete in {path.name} ({len(missing)} ids missing): run --model baseline first")


# ----------------------------------------------------------------------------- subcommands

def load_val_items(results: Path, data: Path) -> list[dict]:
    split = json.loads((results / "train" / "split.json").read_text())
    counts = {}
    for line in (data / "counts.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("split") == "val":
                counts[r["id"]] = r
    items = []
    for v in split["val"]:
        r = counts.get(v["id"])
        if r is None or r.get("sha256") != v["sha256"]:
            die(f"counts.jsonl in {data} does not match split.json for val id {v['id']} (wrong HW_DATA?)")
        p = data / r["file"]
        if not p.is_file():
            die(f"validation image missing: {p}")
        items.append({"id": v["id"], "path": p, "truth": {c: int(r[c]) for c in CLASSES}})
    return items


def common_runner(a, items, out: Path, journal: Path, tag: str) -> Runner:
    u = check_url(a.url)
    key = os.environ.get("AI_API_KEY") or None
    if key is None:
        info("WARNING: AI_API_KEY is not set: requests carry no Bearer header")
    if not a.no_preflight:
        preflight(u, key, a.model, a.probes, a.timeout)
    return Runner(items=items, out=out, journal=journal, model=a.model, tag=tag, url=u, key=key,
                  timeout=a.timeout, concurrency=a.concurrency, limit=a.limit)


def cmd_val(a) -> int:
    tag, _ = identity(need_nonce=False)
    results = Path(a.results)
    items = load_val_items(results, Path(a.data))
    out = results / "train" / "val_predictions.jsonl"
    if a.model == "trained":
        require_baseline_done(out, [it["id"] for it in items], a.allow_out_of_order)
    state = default_state(results) if a.state is None else Path(a.state)
    runner = common_runner(a, items, out, state / f"val.{a.model}.sent.jsonl", tag)
    summary = runner.run()
    rows = [r for r in read_jsonl(out) if r.get("model") == a.model]
    if summary["complete"]:
        m = metrics.summarize(rows)
        summary["metrics"] = m
        info(f"validation {a.model}: status_agreement {metrics.fmt1(m['status_agreement'])} · wape car "
             f"{metrics.fmt1(m['wape_car'])} bus {metrics.fmt1(m['wape_bus'])} truck {metrics.fmt1(m['wape_truck'])}")
    return report(summary, state, "val")


def cmd_hidden(a) -> int:
    tag, nonce = identity(need_nonce=True)
    results, hdir = Path(a.results), Path(a.hidden)
    manifest = hdir / "manifest.csv"
    ids = read_manifest(manifest)
    files = hidden_files(hdir, ids)
    qdir = results / "quality"
    copy = qdir / "manifest.csv"
    text = manifest.read_text(encoding="utf-8")
    if copy.exists() and copy.read_text(encoding="utf-8") != text:
        die(f"{copy} exists and differs from {manifest}")
    if not copy.exists():
        write_atomic(copy, text)
    if a.model == "trained":
        require_baseline_done(qdir / HIDDEN_OUT["baseline"], ids, a.allow_out_of_order)
    items = [{"id": i, "path": files[i]} for i in order_ids(ids, nonce)]
    state = default_state(results) if a.state is None else Path(a.state)
    runner = common_runner(a, items, qdir / HIDDEN_OUT[a.model], state / f"hidden.{a.model}.sent.jsonl", tag)
    return report(runner.run(), state, "hidden")


def cmd_order(a) -> int:
    _, nonce = identity(need_nonce=True)
    hdir = Path(a.hidden)
    ids = read_manifest(hdir / "manifest.csv")
    files = hidden_files(hdir, ids)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["id", "path"])
    for i in order_ids(ids, nonce):
        w.writerow([i, str(files[i].resolve())])
    results = Path(a.results)
    out = Path(a.out) if a.out else default_state(results) / "order.csv"
    if results.resolve() in out.resolve().parents:
        die("the ORDER csv lists hidden_eval paths: keep it outside results/")
    write_atomic(out, buf.getvalue())
    info(f"wrote ORDER of {len(ids)} ids to {out}")
    return 0


def check_file(path: Path, ids: list[str], models: tuple[str, ...], tag: str | None, need_truth: bool) -> list[str]:
    """Problems with a predictions file (empty list = ok)."""
    problems = []
    rows = read_jsonl(path)
    for m in models:
        got = [r.get("id") for r in rows if r.get("model") == m]
        if len(set(got)) != len(got):
            problems.append(f"{m}: duplicate ids")
        if set(got) != set(ids):
            problems.append(f"{m}: {len(set(ids) - set(got))} ids missing, {len(set(got) - set(ids))} unexpected")
    for n, r in enumerate(rows, 1):
        where = f"line {n}"
        if r.get("model") not in models:
            problems.append(f"{where}: model {r.get('model')!r}")
        if tag and r.get("tag") != tag:
            problems.append(f"{where}: tag differs from STUDENT_TAG")
        for k in ("t_send", "t_recv"):
            if not re.match(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$", str(r.get(k))):
                problems.append(f"{where}: {k} is not ISO 8601 ms Z")
        if not isinstance(r.get("status"), int):
            problems.append(f"{where}: status is not an integer")
        if r.get("request_id") is not None and not re.match(r"^[0-9a-f]{32}$", r["request_id"]):
            problems.append(f"{where}: request_id is not 32 hex characters")
        if need_truth != ("truth" in r):
            problems.append(f"{where}: truth {'missing' if need_truth else 'not allowed here'}")
        if r.get("error") is None:
            try:
                ok = r.get("answer") == count_answer(_validate_raw({"raw": r.get("raw")}))
            except (ValueError, TypeError, KeyError):
                ok = False
            if not ok:
                problems.append(f"{where}: answer != count_answer(raw)")
        elif r.get("answer") is not None or r.get("raw") != {}:
            problems.append(f"{where}: error line must have answer null and raw {{}}")
    return problems


def cmd_check(a) -> int:
    tag = os.environ.get("STUDENT_TAG") or None
    path = Path(a.file)
    if a.manifest:
        ids, need_truth = read_manifest(Path(a.manifest)), False
    else:
        ids, need_truth = [v["id"] for v in json.loads(Path(a.split).read_text())["val"]], True
    models = tuple(a.models.split(","))
    problems = check_file(path, ids, models, tag, need_truth)
    for p in problems[:50]:
        print(p)
    print(f"{path.name}: {'OK' if not problems else f'{len(problems)} problem(s)'}")
    return 0 if not problems else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def run_opts(sp):
        sp.add_argument("--model", required=True, choices=MODELS)
        sp.add_argument("--url", default=DEFAULT_URL, help="NGINX base URL (default %(default)s)")
        sp.add_argument("--results", default=str(default_results()))
        sp.add_argument("--state", default=None, help="resume journal dir (default <results>/../eval-state)")
        sp.add_argument("--timeout", type=float, default=TIMEOUT_S)
        sp.add_argument("--concurrency", type=int, default=CONCURRENCY, help=argparse.SUPPRESS)
        sp.add_argument("--limit", type=int, default=None, help="send at most N new items this run (tests)")
        sp.add_argument("--probes", type=int, default=16, help="GET /health probes in the preflight")
        sp.add_argument("--no-preflight", action="store_true")
        sp.add_argument("--allow-out-of-order", action="store_true", help="allow trained before baseline")

    sv = sub.add_parser("val", help="validation through NGINX -> results/train/val_predictions.jsonl")
    run_opts(sv)
    sv.add_argument("--data", default=str(default_data()))
    sh = sub.add_parser("hidden", help="hidden_eval through NGINX in ORDER -> results/quality/")
    run_opts(sh)
    sh.add_argument("--hidden", default=str(default_hidden()))
    so = sub.add_parser("order", help="ORDER as id,path CSV for loadgen")
    so.add_argument("--hidden", default=str(default_hidden()))
    so.add_argument("--results", default=str(default_results()))
    so.add_argument("--out", default=None)
    sc = sub.add_parser("check", help="validate a predictions file")
    sc.add_argument("file")
    g = sc.add_mutually_exclusive_group(required=True)
    g.add_argument("--manifest", help="manifest.csv (hidden predictions)")
    g.add_argument("--split", help="split.json (val_predictions, requires truth)")
    sc.add_argument("--models", default="baseline,trained")
    a = p.parse_args(argv)
    if getattr(a, "concurrency", CONCURRENCY) != CONCURRENCY and getattr(a, "url", DEFAULT_URL) == DEFAULT_URL:
        die("the brief fixes concurrency at 4 for the real run")
    return {"val": cmd_val, "hidden": cmd_hidden, "order": cmd_order, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
