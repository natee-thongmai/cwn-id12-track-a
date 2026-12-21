"""rules.py / metrics.py against hw/test/vectors/rules-vectors.json (shared with rules.mjs) + CONTRACT §8.3.

Run: python3 -m unittest discover -s hw/app/ai/eval -p "test_*.py"
Also runs the same vectors on B08's copy in hw/app/ai/train/train.py (if importable) and prints differences.
"""
from __future__ import annotations

import importlib.util
import io
import json
import shutil
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import metrics  # noqa: E402
import rules  # noqa: E402

VECTORS = HERE.parents[2] / "test" / "vectors" / "rules-vectors.json"
TRAIN_PY = HERE.parent / "train" / "train.py"

# PROBLEM.md §6 worked example (4 images): 50.0 / 7.5 / 0.0 / 9.1
EX_TRUTHS = [{"car": 12, "bus": 1, "truck": 2}, {"car": 20, "bus": 0, "truck": 1},
             {"car": 3, "bus": 1, "truck": 8}, {"car": 5, "bus": 0, "truck": 0}]
EX_ANSWERS = [{"car": 13, "bus": 1, "truck": 2}, {"car": 18, "bus": 0, "truck": 1},
              {"car": 3, "bus": 1, "truck": 7}, {"car": 5, "bus": 0, "truck": 0}]


def _a(car, bus, truck):
    return {"car": car, "bus": bus, "truck": truck}


def minimum_vectors() -> list[dict]:
    """CONTRACT §8.3 minimum set (used in addition to the shared file, which may not have them all)."""
    v = []
    for counts, exp in [((15, 0, 0), "OK"), ((16, 0, 0), "WARN"), ((17, 0, 0), "WARN"), ((30, 0, 0), "WARN"),
                        ((31, 0, 0), "ALERT"), ((32, 0, 0), "ALERT"), ((7, 3, 0), "OK"), ((6, 4, 0), "OK"),
                        ((5, 5, 0), "WARN"), ((9, 0, 7), "WARN"), ((8, 0, 8), "ALERT"), ((7, 0, 9), "ALERT"),
                        ((0, 0, 0), "OK")]:
        v.append(("decide_status", [_a(*counts), 640, 640], exp))
    v += [("decide_status", [_a(5, 0, 0), 640, 319], "INVALID"), ("decide_status", [_a(5, 0, 0), 640, 320], "OK"),
          ("decide_status", [_a(5, 0, 0), 640, 321], "OK"), ("decide_status", [_a(2, 0, 8), 640, 319], "INVALID"),
          ("decide_status", [_a(5, 0, 0), None, None], "INVALID")]
    v += [("g7_pick", [["OK", "WARN"]], "WARN"), ("g7_pick", [["WARN", "ALERT", "INVALID"]], "INVALID"),
          ("g7_pick", [["OK", None, None]], "OK")]
    v += [("count_answer", [{"conf_threshold": 0.25, "boxes": [{"cls": "car", "conf": 0.25}]}], _a(1, 0, 0)),
          ("count_answer", [{"conf_threshold": 0.25, "boxes": [{"cls": "car", "conf": 0.2499}]}], _a(0, 0, 0)),
          ("count_answer", [{"conf_threshold": 0.25, "boxes": [{"cls": "person", "conf": 0.9}]}], _a(0, 0, 0)),
          ("count_answer", [{"conf_threshold": 0.15, "boxes": [{"cls": "truck", "conf": 0.15}]}], _a(0, 0, 1))]
    v += [("g9_ok_rate", [0, 0, 0], {"x10": None, "text": "NA"}), ("g9_ok_rate", [1, 15, 0], {"x10": 63, "text": "6.3"}),
          ("g9_ok_rate", [699, 301, 0], {"x10": 699, "text": "69.9"}),
          ("g9_ok_rate", [701, 299, 0], {"x10": 701, "text": "70.1"})]
    v += [("g10_alert", [699], "red"), ("g10_alert", [700], "none"), ("g10_alert", [None], "none")]
    v += [("bangkok_date", ["2026-12-20T16:59:59.999Z"], "2026-12-20"),
          ("bangkok_date", ["2026-12-20T17:00:00.000Z"], "2026-12-21")]
    v += [("g6_check", [200, 9, False], {"ok": False, "http": 429, "retry_after": 120}),
          ("g6_check", [190, 10, False], {"ok": True, "http": 201, "retry_after": None})]
    seq = [{"id": f"N{i}", "urgent": False} for i in range(1, 11)] + [{"id": f"U{i}", "urgent": True} for i in range(1, 11)]
    v += [("g4_sequence", [seq, 0], "U1 U2 U3 U4 N1 U5 U6 U7 U8 N2 U9 U10 N3 N4 N5 N6 N7 N8 N9 N10".split())]
    up = lambda u, ok_ms, ok=True: {"upstream": u, "last_attempt_ok": ok, "last_ok_ms": ok_ms}  # noqa: E731
    v += [("upstream_states", [100000, [up("A", 95000), up("B", 60000)]], {"A": "up", "B": "down"}),
          ("upstream_states", [100000, [up("A", None, None), up("B", None, None)]], {"A": "up", "B": "up"}),
          ("upstream_states", [100000, [up("A", 99000, False), up("B", 99000)]], {"A": "down", "B": "up"}),
          ("upstream_states", [100000, [up("A", 99000), up("B", 70000)]], {"A": "up", "B": "up"})]
    v += [("attempt_upstream_outcomes", ["127.0.0.1:8101, 127.0.0.1:8201", 200],
           [{"upstream": "127.0.0.1:8101", "ok": False}, {"upstream": "127.0.0.1:8201", "ok": True}]),
          ("attempt_upstream_outcomes", [None, 0], []), ("attempt_upstream_outcomes", ["-", 502], [])]
    v += [("g8_reason", ["﻿abcdefghi　", "reviewer"], {"ok": False, "code": "G8_REASON_SHORT"}),
          ("g11_row", [{"date": "d", "unit": 'a,"b"', "total": 1.0, "ok": True}], 'd,"a,""b""",1,true,,,,,')]
    return [{"id": f"MIN-{n}", "fn": fn, "args": args, "expect": exp} for n, (fn, args, exp) in enumerate(v, 1)]


def metric_vectors() -> list[dict]:
    return [{"id": "METRIC-SA", "fn": "status_agreement", "args": [EX_ANSWERS, EX_TRUTHS], "expect": 50.0},
            {"id": "METRIC-CAR", "fn": "wape", "args": [EX_ANSWERS, EX_TRUTHS, "car"], "expect": 7.5},
            {"id": "METRIC-BUS", "fn": "wape", "args": [EX_ANSWERS, EX_TRUTHS, "bus"], "expect": 0.0},
            {"id": "METRIC-TRUCK", "fn": "wape", "args": [EX_ANSWERS, EX_TRUTHS, "truck"], "expect": 9.1},
            {"id": "METRIC-NULL", "fn": "status_agreement", "args": [[None, None], EX_TRUTHS[:2]], "expect": 0.0},
            {"id": "METRIC-NULL-WAPE", "fn": "wape", "args": [[None, EX_ANSWERS[1]], EX_TRUTHS[:2], "car"],
             "expect": 43.8}]  # (12 + 2) / 32 = 43.75 -> half up


def shared_vectors(scope: str) -> list[dict]:
    data = json.loads(VECTORS.read_text(encoding="utf-8"))
    cases = data.get("cases", data.get("vectors", []))  # CONTRACT §8.2 says "cases"; B04's file uses "vectors"
    return [c for c in cases if c.get("scope") == scope]


def run(module, cases) -> list[str]:
    fails = []
    for c in cases:
        fn = getattr(module, c["fn"], None)
        if fn is None:
            fails.append(f"{c['id']}: no function {c['fn']}")
            continue
        try:
            got = fn(*json.loads(json.dumps(c["args"])))
        except Exception as e:  # report, do not stop at the first failure
            fails.append(f"{c['id']}: {c['fn']} raised {type(e).__name__}: {e}")
            continue
        if got != c["expect"]:
            fails.append(f"{c['id']}: {c['fn']}{tuple(c['args'])!r:.120} -> {got!r}, expected {c['expect']!r}")
    return fails


class SharedVectors(unittest.TestCase):
    def test_file_has_rules_vectors(self):
        self.assertTrue(VECTORS.exists(), VECTORS)
        self.assertGreater(len(shared_vectors("rules")), 50)

    def test_rules_scope(self):
        self.assertEqual(run(rules, shared_vectors("rules")), [])

    def test_metric_scope_in_file(self):
        self.assertEqual(run(metrics, shared_vectors("metric")), [])


class ContractMinimum(unittest.TestCase):
    def test_minimum_rules(self):
        self.assertEqual(run(rules, minimum_vectors()), [])

    def test_problem_example_metrics(self):
        self.assertEqual(run(metrics, metric_vectors()), [])

    def test_limits_match_js(self):
        js = (HERE.parents[1] / "web" / "lib" / "rules.mjs").read_text()
        for k, val in rules.LIMITS.items():
            self.assertIn(f"{k}: {val}", js)


class SameAsJs(unittest.TestCase):
    """The §8.3 minimum vectors give the same results in rules.mjs (node) as in rules.py."""

    def test_minimum_vectors_in_node(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("node not installed")
        mjs = (HERE.parents[1] / "web" / "lib" / "rules.mjs").as_uri()
        script = ("import * as r from %s; let s = ''; process.stdin.on('data', d => s += d); process.stdin.on('end', () => {"
                  "const out = {}; for (const c of JSON.parse(s)) { const n = c.fn.replace(/_([a-z])/g, (_, x) => x.toUpperCase());"
                  "try { out[c.id] = r[n](...c.args); } catch (e) { out[c.id] = 'THROW ' + e.message; } }"
                  "process.stdout.write(JSON.stringify(out)); });" % json.dumps(mjs))
        cases = minimum_vectors()
        p = subprocess.run([node, "--input-type=module", "-e", script], input=json.dumps(cases),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        got = json.loads(p.stdout)
        diff = [f"{c['id']} {c['fn']}: js {got.get(c['id'])!r} expected {c['expect']!r}"
                for c in cases if got.get(c["id"]) != c["expect"]]
        self.assertEqual(diff, [])


class TrainCopy(unittest.TestCase):
    """CONTRACT §8.2: B09 runs scope rules+metric on B08's copy and reports differences."""

    def test_train_py_copy(self):
        if not TRAIN_PY.exists():
            self.skipTest("train.py not present")
        spec = importlib.util.spec_from_file_location("b08_train", TRAIN_PY)
        mod = importlib.util.module_from_spec(spec)
        try:
            with redirect_stderr(io.StringIO()):
                spec.loader.exec_module(mod)
        except Exception as e:
            self.skipTest(f"train.py not importable here: {type(e).__name__}")
        fns = ("count_answer", "r1", "r2", "r3", "r4", "g7_pick", "status_from_counts", "decide_status")
        cases = [c for c in shared_vectors("rules") + minimum_vectors() if c["fn"] in fns] + metric_vectors()
        cases = [c for c in cases if hasattr(mod, c["fn"])]
        fails = run(mod, cases)
        if fails:
            print("\nB08 train.py differs from the vectors:\n  " + "\n  ".join(fails), file=sys.stderr)
        self.assertEqual(fails, [])


if __name__ == "__main__":
    unittest.main()
