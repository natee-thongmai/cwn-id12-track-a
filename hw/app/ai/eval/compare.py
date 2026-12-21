#!/usr/bin/env python3
"""Numbers for results/train/COMPARE.md, recomputed only from files the run wrote.

Validation (has truth): status_agreement + WAPE car/bus/truck for baseline and trained, the difference,
the status confusion matrix, and the error groups of TRAINING-RECIPE §4 with <= 10 validation ids each.
Hidden set (no truth here): line/error counts, upstream share, conf_threshold/imgsz consistency, status
distribution, and baseline/trained disagreements. "review candidates" are hidden ids whose status would
change if boxes within +-0.05 of conf_threshold flipped -- the owner inspects them for M4b (this script
never opens hidden images).

  compare.py [--results DIR] [--json-out PATH] [--md-out PATH]
Defaults print Markdown to stdout and write nothing; COMPARE.md itself is written by the owner.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import metrics  # noqa: E402
from rules import CLASSES, js_round, r1, r2, r3, status_from_counts  # noqa: E402

MODELS = ("baseline", "trained")
STATUSES = ("OK", "WARN", "ALERT")
MAX_IDS = 10
NEAR = 0.05


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def by_model(rows: list[dict]) -> dict[str, list[dict]]:
    return {m: sorted((r for r in rows if r.get("model") == m), key=lambda r: r["id"]) for m in MODELS}


# ----------------------------------------------------------------------------- validation

def error_groups(rows: list[dict]) -> list[dict]:
    """TRAINING-RECIPE §4 groups over rows whose status differs from the truth (one row may be in several)."""
    groups = {
        "a_r2_over_warn": ("R2 เตือนเกินจากสัดส่วนรถใหญ่", []),
        "b_r3_missed": ("พลาด R3 เพราะนับ truck < 8", []),
        "c_t_threshold": ("ข้ามเส้น T = 16 / 31", []),
        "d_car_missing": ("car หาย (นับขาด)", []),
        "d_car_extra": ("car ซ้ำ/เกิน", []),
        "d_truck_extra": ("truck เกิน", []),
        "e_bus_truck_swap": ("bus กับ truck สับสน", []),
        "null_answer": ("ระบบไม่ตอบ (answer = null)", []),
    }
    for r in rows:
        a, t = r.get("answer"), r["truth"]
        if a is None:
            groups["null_answer"][1].append((0, r["id"]))
            continue
        if status_from_counts(a) == status_from_counts(t):
            continue
        size = sum(abs(a[c] - t[c]) for c in CLASSES)
        if r2(a) == "WARN" and r2(t) is None:
            groups["a_r2_over_warn"][1].append((size, r["id"]))
        if r3(t) == "ALERT" and r3(a) is None:
            groups["b_r3_missed"][1].append((t["truck"] - a["truck"], r["id"]))
        if r1(a) != r1(t):
            groups["c_t_threshold"][1].append((size, r["id"]))
        if a["car"] < t["car"]:
            groups["d_car_missing"][1].append((t["car"] - a["car"], r["id"]))
        if a["car"] > t["car"]:
            groups["d_car_extra"][1].append((a["car"] - t["car"], r["id"]))
        if a["truck"] > t["truck"]:
            groups["d_truck_extra"][1].append((a["truck"] - t["truck"], r["id"]))
        db, dt = a["bus"] - t["bus"], a["truck"] - t["truck"]
        if db * dt < 0:
            groups["e_bus_truck_swap"][1].append((min(abs(db), abs(dt)), r["id"]))
    out = [{"group": k, "label": label, "count": len(hits),
            "example_ids": [i for _, i in sorted(hits, key=lambda x: (-x[0], x[1]))[:MAX_IDS]]}
           for k, (label, hits) in groups.items()]
    return sorted(out, key=lambda g: (-g["count"], g["group"]))


def confusion(rows: list[dict]) -> dict:
    m = {t: {p: 0 for p in STATUSES + ("NULL",)} for t in STATUSES}
    for r in rows:
        a = r.get("answer")
        m[status_from_counts(r["truth"])][status_from_counts(a) if a is not None else "NULL"] += 1
    return m


def bias(rows: list[dict]) -> dict:
    return {c: sum((r.get("answer") or metrics.ZERO)[c] - r["truth"][c] for r in rows) for c in CLASSES}


def validation(results: Path) -> dict:
    rows = by_model(read_jsonl(results / "train" / "val_predictions.jsonl"))
    out = {}
    for m, rs in rows.items():
        if rs:
            out[m] = {**metrics.summarize(rs), "bias": bias(rs), "confusion": confusion(rs),
                      "error_groups": error_groups(rs)}
    if all(m in out for m in MODELS):
        b, t = out["baseline"]["status_agreement"], out["trained"]["status_agreement"]
        out["delta_status_agreement"] = None if b is None or t is None else round(t - b, 1)
    cfg_path = results / "train" / "train-config.json"
    if cfg_path.exists():
        sel = json.loads(cfg_path.read_text()).get("selection") or {}
        out["select_reported"] = {k: sel.get(k) for k in ("trained_status_agreement", "baseline_status_agreement")}
    return out


# ----------------------------------------------------------------------------- hidden set

def near_flip(raw: dict) -> bool:
    """True if moving boxes within +-NEAR of conf_threshold across it can change the status."""
    thr = raw["conf_threshold"]
    lo = {c: 0 for c in CLASSES}
    hi = {c: 0 for c in CLASSES}
    for b in raw["boxes"]:
        c, x = b["cls"], js_round(b["conf"] * 10000)
        if x >= js_round((thr + NEAR) * 10000):
            lo[c] += 1
        if x >= js_round((thr - NEAR) * 10000):
            hi[c] += 1
    seen = set()
    for car in range(lo["car"], hi["car"] + 1):
        for bus in range(lo["bus"], hi["bus"] + 1):
            for truck in range(lo["truck"], hi["truck"] + 1):
                seen.add(status_from_counts({"car": car, "bus": bus, "truck": truck}))
                if len(seen) > 1:
                    return True
    return False


def hidden(results: Path) -> dict:
    q = results / "quality"
    files = {"baseline": q / "baseline_predictions.jsonl", "trained": q / "predictions.jsonl"}
    from evaluate import upstream_share  # same grouping as the run summary
    out, status = {}, {}
    for m, p in files.items():
        rows = read_jsonl(p)
        if not rows:
            continue
        st = {r["id"]: (status_from_counts(r["answer"]) if r.get("answer") is not None else "NULL") for r in rows}
        status[m] = st
        out[m] = {"lines": len(rows), "unique_ids": len(st), "errors": sum(1 for r in rows if r.get("error")),
                  "upstreams": upstream_share(rows),
                  "conf_threshold": sorted({r["raw"]["conf_threshold"] for r in rows if r.get("raw")}),
                  "imgsz": sorted({r["raw"]["imgsz"] for r in rows if r.get("raw")}),
                  "status_counts": {s: sum(1 for v in st.values() if v == s) for s in STATUSES + ("NULL",)}}
        if m == "trained":
            out[m]["review_candidates"] = sorted(r["id"] for r in rows if r.get("answer") is None
                                                 or near_flip(r["raw"]))
    if len(status) == 2:
        diff = sorted(i for i in status["trained"] if status["baseline"].get(i) != status["trained"][i])
        out["disagree_baseline_trained"] = {"count": len(diff), "ids": diff}
        same = out["baseline"]["conf_threshold"] == out["trained"]["conf_threshold"] and \
            out["baseline"]["imgsz"] == out["trained"]["imgsz"]
        out["same_settings_both_rounds"] = same
    return out


# ----------------------------------------------------------------------------- Markdown

def f1(v) -> str:
    return metrics.fmt1(v)


def markdown(val: dict, hid: dict) -> str:
    L = ["## Validation (recomputed from `val_predictions.jsonl`)", "",
         "| model | N | errors | status_agreement | wape_car | wape_bus | wape_truck |", "|---|---|---|---|---|---|---|"]
    for m in MODELS:
        if m in val:
            v = val[m]
            L.append(f"| {m} | {v['n']} | {v['errors']} | {f1(v['status_agreement'])} | {f1(v['wape_car'])} | "
                     f"{f1(v['wape_bus'])} | {f1(v['wape_truck'])} |")
    if "delta_status_agreement" in val:
        L += ["", f"trained − baseline (status_agreement) = **{f1(val['delta_status_agreement'])}**"]
    if "select_reported" in val:
        L += ["", f"train.py select reported (direct predict, not via NGINX): {json.dumps(val['select_reported'])}"]
    if "trained" in val:
        t = val["trained"]
        L += ["", "### trained: status confusion (rows = truth, columns = answer)", "",
              "| truth \\ answer | " + " | ".join(STATUSES + ("NULL",)) + " |", "|---" * 5 + "|"]
        for s in STATUSES:
            L.append(f"| {s} | " + " | ".join(str(t["confusion"][s][p]) for p in STATUSES + ("NULL",)) + " |")
        L += ["", f"count bias (Σ answer − Σ truth): {json.dumps(t['bias'])}", "",
              "### trained: error groups (TRAINING-RECIPE §4, status mismatches only, one id may be in several)", "",
              "| group | count | validation ids (≤ 10) |", "|---|---|---|"]
        for g in t["error_groups"]:
            L.append(f"| {g['label']} | {g['count']} | {' '.join(g['example_ids'])} |")
    if hid:
        L += ["", "## Hidden set (no truth on this machine)", "",
              "| model | lines | errors | GPU0 81xx | GPU1 82xx | conf_threshold | imgsz | OK/WARN/ALERT/NULL |",
              "|---|---|---|---|---|---|---|---|"]
        for m in MODELS:
            if m in hid:
                h = hid[m]
                sc = h["status_counts"]
                L.append(f"| {m} | {h['lines']} | {h['errors']} | {h['upstreams']['gpu0_81xx']} | "
                         f"{h['upstreams']['gpu1_82xx']} | {h['conf_threshold']} | {h['imgsz']} | "
                         f"{sc['OK']}/{sc['WARN']}/{sc['ALERT']}/{sc['NULL']} |")
        if "disagree_baseline_trained" in hid:
            L += ["", f"baseline vs trained status differ on {hid['disagree_baseline_trained']['count']} ids · "
                      f"same conf_threshold/imgsz both rounds: {hid['same_settings_both_rounds']}"]
        if "trained" in hid:
            c = hid["trained"]["review_candidates"]
            L += ["", f"review candidates for M4b (status flips within ±{NEAR} of conf_threshold, or no answer): "
                      f"{len(c)} ids — owner checks the images and picks ≤ 10 with reasons"]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--results", default=os.environ.get("HW_RESULTS", "/root/hw/results"))
    p.add_argument("--json-out", default=None)
    p.add_argument("--md-out", default=None)
    a = p.parse_args(argv)
    results = Path(a.results).expanduser()
    val, hid = validation(results), hidden(results)
    if not val and not hid:
        print(f"no predictions under {results}", file=sys.stderr)
        return 1
    md = markdown(val, hid)
    if a.json_out:
        write_atomic(Path(a.json_out), json.dumps({"validation": val, "hidden": hid}, ensure_ascii=False, indent=2) + "\n")
    if a.md_out:
        write_atomic(Path(a.md_out), md)
    sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
