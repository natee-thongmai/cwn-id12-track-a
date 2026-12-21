#!/usr/bin/env python3
"""RoadCount (id12 · Track A) - dataset preparation, YOLO11s fine-tuning and checkpoint selection.

One file, several subcommands (GPU steps run on the rented machine, see TRAINING-RECIPE.md):

  install    pip install the pinned stack: ultralytics==8.3.230 polars scipy opencv-python-headless
             (--apt also installs libgl1 libglib2.0-0; rented machine only)
  check      verify versions / imports / CUDA / identity; --fetch-weights downloads yolo11s.pt (phase setup)
  class-map  write results/train/class-map.json (12 raw categories -> car / bus / truck)
  prepare    HF parquet of split train + validation ONLY -> YOLO dataset, split.json, DATA-CARD.md (phase setup)
  train      fine-tune yolo11s.pt once; epochs planned from the measured s/epoch, never `time=` (phase train)
  select     sweep checkpoint x conf_threshold on validation by status_agreement (R1-R3 + G7)
  selftest   rules/metrics against CONTRACT §8.3 (+ hw/test/vectors/rules-vectors.json when present)
  smoke      CPU smoke test on 20 images in a temp dir (local machine, no GPU)

Identity is read from the environment only: NONCE (never printed or written anywhere), SEED (optional,
must equal int(sha256(NONCE)[:8], 16) when NONCE is set) and STUDENT_TAG. The dataset split `test`
(966 images) and hidden_eval/ are never downloaded, read or listed.

Typical rented-machine run (paths default to ~/hw/results and ~/hw/data/roadcount):
  echo setup > ~/hw/PHASE
  python3 train.py install --apt && python3 train.py check --require-cuda --fetch-weights
  python3 train.py prepare
  echo train > ~/hw/PHASE
  python3 train.py train --batch 32
  python3 train.py select
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import importlib.util
import io
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

ULTRALYTICS_PIN = "8.3.230"  # 8.4.x broke loss_items in the previous round
PIP_PACKAGES = [f"ultralytics=={ULTRALYTICS_PIN}", "polars", "scipy", "opencv-python-headless"]
APT_PACKAGES = ["libgl1", "libglib2.0-0"]

HF_DATASET = "Francesco/vehicles-q0x2v"
HF_REVISION = "c8685b5cdb5d505fe9e79286a8c532729bcac470"
HF_SPLITS = {"train": "train", "validation": "val"}  # HF split -> our split; `test` is never allowed
HF_FALLBACK_FILES = {
    "train": ["data/train-00000-of-00001-9656595db06ccb29.parquet"],
    "validation": ["data/validation-00000-of-00001-ca8cc590e7de3d43.parquet"],
}
EXPECTED_COUNTS = {"train": 2634, "val": 458}

CLASS_NAMES = ["car", "bus", "truck"]
CATEGORY_TO_CLASS = {5: 0, 1: 1, 3: 1, 4: 1, 7: 1, 2: 2, 6: 2, 8: 2, 9: 2, 10: 2, 11: 2, 12: 2}
RAW_CATEGORY_NAMES = {
    0: "vehicles", 1: "big bus", 2: "big truck", 3: "bus-l-", 4: "bus-s-", 5: "car", 6: "mid truck",
    7: "small bus", 8: "small truck", 9: "truck-l-", 10: "truck-m-", 11: "truck-s-", 12: "truck-xl-",
}
COCO_BASELINE = {2: "car", 5: "bus", 7: "truck"}  # yolo11s.pt (COCO) classes counted by the baseline

TAG_RE = re.compile(r"^hw-12a-[a-z0-9]{6}$")
RAW_CONF_MIN = 0.10
CONF_GRID = [round(0.10 + 0.05 * i, 2) for i in range(17)]  # 0.10 .. 0.90
DEFAULT_IMGSZ = 640
DEFAULT_NMS_IOU = 0.7
TRAIN_LOG_HEADER = ["tag", "ts_utc", "step", "epoch", "train_loss", "lr", "gpu_mem_mb"]
VAL_LOG_HEADER = ["tag", "ts_utc", "epoch", "step", "val_loss", "val_metric"]
SWEEP_HEADER = ["checkpoint", "epoch", "conf_threshold", "imgsz", "nms_iou",
                "status_agreement", "wape_car", "wape_bus", "wape_truck"]
STATUS_RANK = {"OK": 0, "WARN": 1, "ALERT": 2, "INVALID": 3}

REPO_ROOT = Path(__file__).resolve().parents[4]  # hw/app/ai/train/train.py -> repo root

# curves.png colours (dataviz reference palette, light surface)
SURFACE, INK, INK_2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
SERIES_TRAIN, SERIES_VAL = "#2a78d6", "#eb6834"


# ----------------------------------------------------------------------------- small helpers

def info(msg: str) -> None:
    print(f"[train.py] {msg}", flush=True)


def die(msg: str, code: int = 2):
    print(f"[train.py] ERROR: {msg}", file=sys.stderr, flush=True)
    raise SystemExit(code)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_bytes_atomic(path: Path, data: bytes) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def write_text_if_changed(path: Path, text: str) -> bool:
    """Atomic write (.tmp + rename) that leaves an identical existing file untouched."""
    path = Path(path)
    data = text.encode("utf-8")
    if path.exists() and path.read_bytes() == data:
        return False
    write_bytes_atomic(path, data)
    return True


def write_json(path: Path, obj) -> bool:
    return write_text_if_changed(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def read_json(path: Path, default=None):
    path = Path(path)
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def copy_atomic(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".tmp")
    shutil.copyfile(src, tmp)
    os.replace(tmp, dst)


def read_csv(path: Path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class CsvAppender:
    """Append-only CSV log: header once, one flushed line per row (the recorder hashes it while running)."""

    def __init__(self, path: Path, header: list[str]):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        new = not self.path.exists() or self.path.stat().st_size == 0
        self.f = open(self.path, "a", newline="", encoding="utf-8")
        self.w = csv.writer(self.f, lineterminator="\n")
        if new:
            self.w.writerow(header)
            self.f.flush()

    def write(self, row: list) -> None:
        self.w.writerow(row)
        self.f.flush()

    def close(self) -> None:
        self.f.close()


def default_results() -> str:
    return str(Path(os.environ.get("HW_RESULTS", "~/hw/results")).expanduser())


def default_data() -> str:
    return str(Path(os.environ.get("HW_DATA", "~/hw/data/roadcount")).expanduser())


def default_phase_file() -> str:
    return str(Path(os.environ.get("HW_PHASE_FILE", "~/hw/PHASE")).expanduser())


def check_phase(a, allowed: set[str]) -> None:
    if a.ignore_phase:
        return
    pf = Path(a.phase_file)
    want = " | ".join(sorted(allowed))
    if not pf.exists():
        die(f"{pf} not found: run `echo {sorted(allowed)[0]} > {pf}` first (or --ignore-phase off the rented machine)")
    phase = pf.read_text(encoding="utf-8").strip()
    if phase not in allowed:
        die(f"phase is '{phase}' but this step must run in phase {want} (echo <phase> > {pf})")


_TORCH = None


def gpu_mem_mb() -> int:
    global _TORCH
    if _TORCH is None:
        try:
            import torch
            _TORCH = torch
        except Exception:
            _TORCH = False
    if _TORCH and _TORCH.cuda.is_available():
        return int(_TORCH.cuda.memory_reserved() / 2 ** 20)
    return 0


# ----------------------------------------------------------------------------- identity (env only)

def seed_from_nonce(nonce: str) -> int:
    return int(hashlib.sha256(nonce.encode()).hexdigest()[:8], 16)


def env_identity(strict: bool = True) -> dict:
    """{"tag", "seed"} from NONCE / SEED / STUDENT_TAG. The NONCE value never leaves this function."""
    nonce = os.environ.get("NONCE", "").strip()
    seed_env = os.environ.get("SEED", "").strip()
    tag = os.environ.get("STUDENT_TAG", "").strip()
    problems, seed = [], None
    if nonce:
        seed = seed_from_nonce(nonce)
        if seed_env and seed_env != str(seed):
            problems.append("SEED in env differs from int(sha256(NONCE)[:8], 16)")
        if tag and tag != "hw-12a-" + nonce[:6]:
            problems.append("STUDENT_TAG != 'hw-12a-' + first 6 characters of NONCE")
    elif seed_env.isdigit():
        seed = int(seed_env)
        problems.append("NONCE not set: SEED cannot be checked against the formula")
    else:
        problems.append("set NONCE (preferred) or SEED in the environment")
    if not TAG_RE.match(tag):
        problems.append("STUDENT_TAG must match ^hw-12a-[a-z0-9]{6}$")
    hard = [p for p in problems if not p.startswith("NONCE not set")]
    if hard and strict:
        die("; ".join(hard))
    for p in problems:
        info("WARNING: " + p)
    return {"tag": tag, "seed": seed}


# ----------------------------------------------------------------------------- rules + metrics (CONTRACT §8)

def _x10000(v) -> int:
    return int(math.floor(float(v) * 10000 + 0.5))  # JS Math.round for v >= 0


def count_answer(raw: dict) -> dict:
    thr = _x10000(raw["conf_threshold"])
    out = {"car": 0, "bus": 0, "truck": 0}
    for b in raw.get("boxes") or []:
        if b.get("cls") in out and _x10000(b["conf"]) >= thr:
            out[b["cls"]] += 1
    return out


def r1(a: dict) -> str:
    t = a["car"] + a["bus"] + a["truck"]
    return "OK" if t <= 15 else ("WARN" if t <= 30 else "ALERT")


def r2(a: dict):
    t, h = a["car"] + a["bus"] + a["truck"], a["bus"] + a["truck"]
    return "WARN" if t >= 1 and h * 100 > 40 * t else None


def r3(a: dict):
    return "ALERT" if a["truck"] >= 8 else None


def r4(width, height):
    return "INVALID" if width is None or height is None or min(width, height) < 320 else None


def g7_pick(statuses):
    best = None
    for s in statuses:
        if s is not None and (best is None or STATUS_RANK[s] > STATUS_RANK[best]):
            best = s
    return best


def status_from_counts(a: dict) -> str:
    return g7_pick([r1(a), r2(a), r3(a)])


def decide_status(a: dict, width, height) -> str:
    return g7_pick([r1(a), r2(a), r3(a), r4(width, height)])


def _pct_x10(num: int, den: int) -> int:
    """round(num / den * 100, 1) half-up, returned as an integer x10."""
    return (num * 2000 + den) // (2 * den)


def status_agreement_x10(answers: list, truths: list):
    if len(answers) != len(truths):
        raise ValueError("answers and truths differ in length")
    if not truths:
        return None
    hit = sum(1 for a, t in zip(answers, truths)
              if a is not None and status_from_counts(a) == status_from_counts(t))
    return _pct_x10(hit, len(truths))


def wape_x10(answers: list, truths: list, cls: str):
    """WAPE of one class, or of all 3 classes pooled when cls == "all"; answer None counts as 0."""
    if len(answers) != len(truths):
        raise ValueError("answers and truths differ in length")
    classes = CLASS_NAMES if cls == "all" else [cls]
    num = sum(abs((a[c] if a is not None else 0) - t[c]) for a, t in zip(answers, truths) for c in classes)
    den = sum(t[c] for t in truths for c in classes)
    return None if den == 0 else _pct_x10(num, den)


def status_agreement(answers: list, truths: list):
    x = status_agreement_x10(answers, truths)
    return None if x is None else x / 10


def wape(answers: list, truths: list, cls: str):
    x = wape_x10(answers, truths, cls)
    return None if x is None else x / 10


def fmt_x10(x10) -> str:
    return "NA" if x10 is None else f"{x10 // 10}.{x10 % 10}"


RULE_FUNCS = {
    "count_answer": count_answer, "r1": r1, "r2": r2, "r3": r3, "r4": r4, "g7_pick": g7_pick,
    "status_from_counts": status_from_counts, "decide_status": decide_status,
    "status_agreement": status_agreement, "wape": wape,
}


def builtin_vectors() -> list[tuple[str, list, object]]:
    def ans(c, b, t):
        return {"car": c, "bus": b, "truck": t}

    def raw(conf, cls="car"):
        return {"boxes": [{"cls": cls, "conf": conf, "xyxy": [0, 0, 1, 1]}], "conf_threshold": 0.25, "imgsz": 640}

    v = [("decide_status", [ans(*cbt), 640, 640], exp) for cbt, exp in [
        ((15, 0, 0), "OK"), ((16, 0, 0), "WARN"), ((17, 0, 0), "WARN"),
        ((30, 0, 0), "WARN"), ((31, 0, 0), "ALERT"), ((32, 0, 0), "ALERT"),
        ((7, 3, 0), "OK"), ((6, 4, 0), "OK"), ((5, 5, 0), "WARN"),
        ((9, 0, 7), "WARN"), ((8, 0, 8), "ALERT"), ((7, 0, 9), "ALERT"), ((0, 0, 0), "OK")]]
    v += [("decide_status", [ans(5, 0, 0), 640, 319], "INVALID"),
          ("decide_status", [ans(5, 0, 0), 640, 320], "OK"),
          ("decide_status", [ans(5, 0, 0), 640, 321], "OK"),
          ("decide_status", [ans(2, 0, 8), 640, 319], "INVALID"),
          ("decide_status", [ans(5, 0, 0), None, None], "INVALID"),
          ("g7_pick", [["OK", "WARN"]], "WARN"),
          ("g7_pick", [["WARN", "ALERT", "INVALID"]], "INVALID"),
          ("g7_pick", [["OK", None, None]], "OK"),
          ("count_answer", [raw(0.25)], ans(1, 0, 0)),
          ("count_answer", [raw(0.2499)], ans(0, 0, 0)),
          ("count_answer", [raw(0.9, "person")], ans(0, 0, 0)),
          ("status_from_counts", [ans(12, 1, 2)], "OK"),
          ("status_from_counts", [ans(13, 1, 2)], "WARN")]
    answers = [ans(13, 1, 2), ans(18, 0, 1), ans(3, 1, 7), ans(5, 0, 0)]  # PROBLEM.md §6 worked example
    truths = [ans(12, 1, 2), ans(20, 0, 1), ans(3, 1, 8), ans(5, 0, 0)]
    v += [("status_agreement", [answers, truths], 50.0), ("wape", [answers, truths, "car"], 7.5),
          ("wape", [answers, truths, "bus"], 0.0), ("wape", [answers, truths, "truck"], 9.1)]
    return v


def run_vectors(quiet: bool = False) -> tuple[int, list[str]]:
    cases = [(f"builtin-{i}", fn, args, exp) for i, (fn, args, exp) in enumerate(builtin_vectors())]
    vec_file = REPO_ROOT / "hw" / "test" / "vectors" / "rules-vectors.json"
    if vec_file.exists():
        for c in read_json(vec_file, {}).get("cases", []):
            if c.get("scope") in ("rules", "metric") and c.get("fn") in RULE_FUNCS:
                cases.append((c.get("id", "?"), c["fn"], c["args"], c["expect"]))
    failures = []
    for cid, fn, args, exp in cases:
        try:
            got = RULE_FUNCS[fn](*args)
        except Exception as e:  # noqa: BLE001 - report every vector
            got = f"raised {e!r}"
        if got != exp:
            failures.append(f"{cid} {fn}{tuple(args)!r}: expected {exp!r} got {got!r}")
    if not quiet:
        src = f" + {vec_file.relative_to(REPO_ROOT)}" if vec_file.exists() else ""
        info(f"selftest: {len(cases) - len(failures)}/{len(cases)} vectors pass (CONTRACT §8.3{src})")
        for f in failures:
            info("  FAIL " + f)
    return len(cases), failures


def cmd_selftest(a) -> int:
    _, failures = run_vectors()
    return 1 if failures else 0


# ----------------------------------------------------------------------------- dataset sources

def _http_get(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "roadcount-train/1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _guard_split(hf_split: str) -> None:
    if hf_split not in HF_SPLITS:
        die(f"split '{hf_split}' is not allowed (only train and validation; never test)")


def hf_parquet_files() -> dict[str, list[tuple[str, str | None]]]:
    """HF split -> [(path in repo, lfs sha256)] for the allowed splits only."""
    url = f"https://huggingface.co/api/datasets/{HF_DATASET}/revision/{HF_REVISION}?blobs=true"
    try:
        meta = json.loads(_http_get(url))
        found: dict[str, list] = {}
        for s in meta.get("siblings", []):
            m = re.match(r"^data/(train|validation)-\d+-of-\d+-[0-9a-f]+\.parquet$", s.get("rfilename", ""))
            if m:
                found.setdefault(m.group(1), []).append((s["rfilename"], (s.get("lfs") or {}).get("sha256")))
        if set(found) == set(HF_SPLITS):
            return {k: sorted(v) for k, v in found.items()}
        info("WARNING: HF listing incomplete; using pinned file names")
    except Exception as e:  # noqa: BLE001
        info(f"WARNING: HF listing failed ({e.__class__.__name__}); using pinned file names")
    return {k: [(f, None) for f in v] for k, v in HF_FALLBACK_FILES.items()}


def hf_download(path_in_repo: str, dest_dir: Path, expect_sha: str | None) -> tuple[Path, str]:
    if "test" in Path(path_in_repo).name:
        die("refusing to download a test file")
    dest = dest_dir / Path(path_in_repo).name
    if dest.exists():
        digest = sha256_file(dest)
        if expect_sha is None or digest == expect_sha:
            return dest, digest
    dest_dir.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/datasets/{HF_DATASET}/resolve/{HF_REVISION}/{urllib.parse.quote(path_in_repo)}"
    part = dest.with_name(dest.name + ".part")
    info(f"download {path_in_repo} @ {HF_REVISION[:8]}")
    req = urllib.request.Request(url, headers={"User-Agent": "roadcount-train/1"})
    with urllib.request.urlopen(req, timeout=300) as r, open(part, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    digest = sha256_file(part)
    if expect_sha and digest != expect_sha:
        part.unlink(missing_ok=True)
        die(f"sha256 mismatch for {path_in_repo}")
    os.replace(part, dest)
    return dest, digest


def _norm_row(image_id, data, width, height, objects) -> dict:
    if isinstance(objects, list):  # list of {"bbox", "category"} instead of a struct of lists
        bboxes = [o["bbox"] for o in objects]
        cats = [o["category"] for o in objects]
    else:
        objects = objects or {}
        bboxes, cats = objects.get("bbox") or [], objects.get("category") or []
    return {"image_id": int(image_id), "bytes": bytes(data), "width": width, "height": height,
            "bbox": [[float(x) for x in b] for b in bboxes], "category": [int(c) for c in cats]}


def iter_parquet_rows(paths: list[Path]):
    import polars as pl
    for path in paths:
        df = pl.read_parquet(path)
        for row in df.iter_rows(named=True):
            img = row["image"]
            data = img["bytes"] if isinstance(img, dict) else img
            yield _norm_row(row["image_id"], data, row.get("width"), row.get("height"), row.get("objects"))


def iter_hf_rows_api(hf_split: str, offset: int, length: int):
    """datasets-server rows API (preview / smoke only: images may be re-encoded by the viewer)."""
    _guard_split(hf_split)
    got = 0
    while got < length:
        n = min(100, length - got)
        url = ("https://datasets-server.huggingface.co/rows?dataset=" + urllib.parse.quote(HF_DATASET, safe="")
               + f"&config=default&split={hf_split}&offset={offset + got}&length={n}")
        rows = json.loads(_http_get(url)).get("rows", [])
        if not rows:
            break
        for r in rows:
            row = r["row"]
            yield _norm_row(row["image_id"], _http_get(row["image"]["src"]), row.get("width"),
                            row.get("height"), row.get("objects"))
        got += len(rows)


def iter_synthetic_rows(split: str, n: int, seed: int, dup_of: bytes | None = None):
    """Small 640x640 images with boxes in the HF schema (COCO xywh, raw categories 0-12)."""
    from PIL import Image, ImageDraw
    rng = random.Random(f"{seed}:{split}")
    colours = {0: (40, 90, 200), 1: (230, 120, 40), 2: (200, 40, 40)}
    for i in range(n):
        if dup_of is not None and i == n - 1:  # exercise the cross-split duplicate report
            yield {"image_id": i, "bytes": dup_of, "width": 640, "height": 640, "bbox": [], "category": []}
            continue
        img = Image.new("RGB", (640, 640), (90, 90, 90))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 260, 639, 380], fill=(125, 125, 125))
        bboxes, cats = [], []
        for _ in range(rng.choice([2, 6, 12, 18, 26, 34])):
            w, h = rng.randint(18, 80), rng.randint(18, 80)
            x, y = rng.uniform(-15, 640 - w / 2), rng.uniform(0, 640 - h)  # some boxes cross the border
            cat = rng.randrange(13)
            d.rectangle([x, y, x + w, y + h], fill=colours.get(CATEGORY_TO_CLASS.get(cat), (210, 210, 210)))
            bboxes.append([x, y, float(w), float(h)])
            cats.append(cat)
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=85)
        yield {"image_id": i, "bytes": buf.getvalue(), "width": 640, "height": 640, "bbox": bboxes, "category": cats}


def build_sources(a) -> tuple[dict, dict]:
    """our split -> zero-arg iterator factory, plus provenance for DATA-CARD.md."""
    prov = {"dataset": HF_DATASET, "revision": HF_REVISION, "source": a.source, "files": []}
    if a.source == "hf":
        cache = Path(a.data) / "_hf"
        files = {}
        for hf_split, entries in hf_parquet_files().items():
            _guard_split(hf_split)
            paths = []
            for rfile, lfs_sha in entries:
                p, digest = hf_download(rfile, cache, lfs_sha)
                paths.append(p)
                prov["files"].append({"split": hf_split, "file": rfile, "sha256": digest})
            files[HF_SPLITS[hf_split]] = paths
        return {s: (lambda p=p: iter_parquet_rows(p)) for s, p in files.items()}, prov
    if a.source == "parquet-dir":
        files = {"train": [], "val": []}
        for p in sorted(Path(a.parquet_dir).glob("*.parquet")):
            m = re.match(r"^(train|validation)-", p.name)
            if not m:
                info(f"ignore {p.name} (only train-* and validation-* are used)")
                continue
            files[HF_SPLITS[m.group(1)]].append(p)
            prov["files"].append({"split": m.group(1), "file": p.name, "sha256": sha256_file(p)})
        if not files["train"] or not files["val"]:
            die(f"{a.parquet_dir} needs train-*.parquet and validation-*.parquet")
        return {s: (lambda p=p: iter_parquet_rows(p)) for s, p in files.items()}, prov
    limits = {"train": a.limit_train, "val": a.limit_val}
    if a.source == "hf-rows":
        prov["note"] = "datasets-server rows API preview (not the parquet bytes): smoke/preview only"
        return {"train": lambda: iter_hf_rows_api("train", 0, limits["train"]),
                "val": lambda: iter_hf_rows_api("validation", 0, limits["val"])}, prov
    prov.update(dataset="synthetic", revision="-", note="synthetic images for the smoke test; not real data")
    first = next(iter_synthetic_rows("train", 1, a.synthetic_seed))["bytes"]
    return {"train": lambda: iter_synthetic_rows("train", limits["train"], a.synthetic_seed),
            "val": lambda: iter_synthetic_rows("val", limits["val"], a.synthetic_seed, dup_of=first)}, prov


# ----------------------------------------------------------------------------- prepare (phase setup)

def class_map() -> dict:
    return {"classes": {str(i): n for i, n in enumerate(CLASS_NAMES)},
            "category_to_class": {str(k): v for k, v in CATEGORY_TO_CLASS.items()}}


def cmd_class_map(a) -> int:
    path = Path(a.results) / "train" / "class-map.json"
    info(("wrote " if write_json(path, class_map()) else "unchanged ") + str(path))
    return 0


def image_ext(data: bytes) -> str:
    if data[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    die("image is neither JPEG nor PNG")


def convert_objects(bboxes, cats, w: int, h: int) -> dict:
    """COCO xywh boxes of raw categories -> YOLO lines of 3 classes + truth counts."""
    lines, counts = [], dict.fromkeys(CLASS_NAMES, 0)
    raw, dropped, degenerate = defaultdict(int), defaultdict(int), 0
    for (x, y, bw, bh), cat in zip(bboxes, cats):
        raw[cat] += 1
        cls = CATEGORY_TO_CLASS.get(cat)
        if cls is None:
            dropped[cat] += 1
            continue
        counts[CLASS_NAMES[cls]] += 1  # truth counts every mapped object
        x0, y0, x1, y1 = max(0.0, x), max(0.0, y), min(float(w), x + bw), min(float(h), y + bh)
        if x1 <= x0 or y1 <= y0:
            degenerate += 1
            continue
        lines.append(f"{cls} {(x0 + x1) / 2 / w:.6f} {(y0 + y1) / 2 / h:.6f} {(x1 - x0) / w:.6f} {(y1 - y0) / h:.6f}")
    return {"lines": lines, "counts": counts, "raw": dict(raw), "dropped": dict(dropped), "degenerate": degenerate}


def cmd_prepare(a) -> int:
    check_phase(a, {"setup"})
    ident = env_identity(strict=False)
    from PIL import Image
    results, data_root = Path(a.results), Path(a.data)
    sources, prov = build_sources(a)
    records: dict[str, list] = {"train": [], "val": []}
    for split in ("train", "val"):
        img_dir, lbl_dir = data_root / "images" / split, data_root / "labels" / split
        img_dir.mkdir(parents=True, exist_ok=True)
        lbl_dir.mkdir(parents=True, exist_ok=True)
        keep, seen = set(), set()
        for row in sources[split]():
            rid = f"{split}-{row['image_id']:05d}"
            if rid in seen:
                die(f"duplicate image_id in split {split}: {row['image_id']}")
            seen.add(rid)
            data = row["bytes"]
            digest, ext = sha256_bytes(data), image_ext(data)
            with Image.open(io.BytesIO(data)) as im:
                w, h = im.size
            conv = convert_objects(row["bbox"], row["category"], w, h)
            img_path, lbl_path = img_dir / f"{rid}{ext}", lbl_dir / f"{rid}.txt"
            if not (img_path.exists() and sha256_file(img_path) == digest):
                write_bytes_atomic(img_path, data)
            write_text_if_changed(lbl_path, "".join(line + "\n" for line in conv["lines"]))
            keep.update({img_path.name, lbl_path.name})
            records[split].append({"id": rid, "file": f"images/{split}/{img_path.name}", "sha256": digest,
                                   "width": w, "height": h, "meta_size_ok": (row["width"], row["height"]) in
                                   ((w, h), (None, None)), **conv["counts"], "raw": conv["raw"],
                                   "dropped": conv["dropped"], "degenerate": conv["degenerate"],
                                   "labels": len(conv["lines"])})
        for d in (img_dir, lbl_dir):  # stale files from an earlier run would leak into training
            for p in d.iterdir():
                if p.name not in keep:
                    p.unlink()
        for cache in (data_root / "labels").glob("*.cache"):
            cache.unlink()
        info(f"{split}: {len(records[split])} images")
    for split, n in EXPECTED_COUNTS.items():
        if len(records[split]) != n and not a.allow_count_mismatch:
            die(f"{split} has {len(records[split])} images, PROBLEM.md requires {n}")
    counts_lines = "".join(json.dumps({"split": s, **{k: r[k] for k in ("id", "file", "sha256", "width", "height",
                                                                     "car", "bus", "truck")}}) + "\n"
                           for s in ("train", "val") for r in records[s])
    write_text_if_changed(data_root / "counts.jsonl", counts_lines)
    write_text_if_changed(data_root / "data.yaml", (
        f"# written by hw/app/ai/train/train.py prepare\npath: {data_root.resolve()}\n"
        "train: images/train\nval: images/val\nnames:\n  0: car\n  1: bus\n  2: truck\n"))
    tdir = results / "train"
    split_obj = {s: [{"id": r["id"], "sha256": r["sha256"]} for r in records[s]] for s in ("train", "val")}
    write_json(tdir / "split.json", split_obj)
    write_json(tdir / "class-map.json", class_map())
    write_text_if_changed(tdir / "DATA-CARD.md", render_data_card(records, prov, ident["tag"]))
    info(f"wrote {tdir}/split.json, class-map.json, DATA-CARD.md · dataset at {data_root}")
    return 0


def _dups(records: dict) -> dict:
    by_sha = defaultdict(list)
    for s in ("train", "val"):
        for r in records[s]:
            by_sha[r["sha256"]].append((s, r["id"]))
    groups = [v for v in by_sha.values() if len(v) > 1]
    return {"train": [g for g in groups if all(s == "train" for s, _ in g)],
            "val": [g for g in groups if all(s == "val" for s, _ in g)],
            "cross": [g for g in groups if {s for s, _ in g} == {"train", "val"}]}


def render_data_card(records: dict, prov: dict, tag: str) -> str:
    def total(r):
        return r["car"] + r["bus"] + r["truck"]

    L = ["# DATA-CARD · RoadCount (id12 · Track A)", "",
         f"สร้างโดย `hw/app/ai/train/train.py prepare` · tag `{tag or '-'}` · {utc_now()}", ""]
    if prov.get("note"):
        L += [f"> **หมายเหตุ:** {prov['note']}", ""]
    L += ["## 1. ที่มา", "",
          f"- Dataset: `{prov['dataset']}` · revision `{prov['revision']}` · แหล่ง `{prov['source']}`",
          "- ใช้เฉพาะ split `train` → `train` และ `validation` → `val` · **ไม่ดาวน์โหลด/ไม่ใช้ split `test` (966 ภาพ)** · ไม่แตะ `hidden_eval/`",
          "- ใช้ split ตามที่ Dataset กำหนด ไม่สุ่มแบ่งใหม่ · `SEED` (จาก `NONCE`) ใช้เป็น seed ของการเทรน"]
    for f in prov.get("files", []):
        L.append(f"- ไฟล์ `{f['file']}` sha256 `{f['sha256']}`")
    L += ["", "## 2. จำนวนภาพ", "", "| split | ภาพ | ที่โจทย์กำหนด | ตรง |", "|---|---|---|---|"]
    for s in ("train", "val"):
        n = len(records[s])
        L.append(f"| {s} | {n} | {EXPECTED_COUNTS[s]} | {'✓' if n == EXPECTED_COUNTS[s] else '✗'} |")
    L += ["", "## 3. จำนวนรถตามคลาส (หลังแปลง 12 → 3 คลาส ตาม `class-map.json`)", "",
          "| split | car | bus | truck | รวม | เฉลี่ยคัน/ภาพ | สูงสุดคัน/ภาพ | ภาพที่ไม่มีรถ |", "|---|---|---|---|---|---|---|---|"]
    for s in ("train", "val"):
        rs = records[s]
        c = {k: sum(r[k] for r in rs) for k in CLASS_NAMES}
        tot = sum(c.values())
        mean = tot / len(rs) if rs else 0
        L.append(f"| {s} | {c['car']} | {c['bus']} | {c['truck']} | {tot} | {mean:.1f} | "
                 f"{max((total(r) for r in rs), default=0)} | {sum(1 for r in rs if total(r) == 0)} |")
    L += ["", "## 4. category ดิบ → คลาส", "", "| category | ชื่อ | คลาสที่ใช้ | train | val |", "|---|---|---|---|---|"]
    for cat, name in RAW_CATEGORY_NAMES.items():
        cls = CATEGORY_TO_CLASS.get(cat)
        cnt = [sum(r["raw"].get(cat, 0) for r in records[s]) for s in ("train", "val")]
        L.append(f"| {cat} | {name} | {CLASS_NAMES[cls] if cls is not None else '**ทิ้ง**'} | {cnt[0]} | {cnt[1]} |")
    other = {c for s in ("train", "val") for r in records[s] for c in r["raw"] if c not in RAW_CATEGORY_NAMES}
    for cat in sorted(other):
        cnt = [sum(r["raw"].get(cat, 0) for r in records[s]) for s in ("train", "val")]
        L.append(f"| {cat} | (ไม่รู้จัก) | **ทิ้ง** | {cnt[0]} | {cnt[1]} |")
    L += ["", "category ที่ไม่อยู่ในตารางของโจทย์ (เช่น `0` = `vehicles` ซึ่งเป็นชื่อกลุ่ม) ถูกทิ้ง ไม่นับเป็นเฉลยและไม่ใช้เทรน", "",
          "## 5. สถานะจากเฉลย (R1–R3 + G7 ไม่ใช้ R4)", "",
          "| split | OK | WARN | ALERT | R2 เข้า (H > 40%) | R3 เข้า (truck ≥ 8) |", "|---|---|---|---|---|---|"]
    for s in ("train", "val"):
        rs = records[s]
        st = defaultdict(int)
        for r in rs:
            st[status_from_counts(r)] += 1
        L.append(f"| {s} | {st['OK']} | {st['WARN']} | {st['ALERT']} | {sum(1 for r in rs if r2(r))} | "
                 f"{sum(1 for r in rs if r3(r))} |")
    d = _dups(records)
    L += ["", "## 6. ภาพซ้ำ (sha256 ของไฟล์ภาพ)", "", "| ภายใน train | ภายใน val | ข้าม train/val |", "|---|---|---|",
          f"| {len(d['train'])} กลุ่ม | {len(d['val'])} กลุ่ม | {len(d['cross'])} กลุ่ม |", ""]
    examples = [" = ".join(i for _, i in g) for g in (d["cross"] + d["train"] + d["val"])[:10]]
    if examples:
        L += ["ตัวอย่าง (≤ 10 กลุ่ม): " + " · ".join(f"`{e}`" for e in examples), "",
              "คงไว้ทุกภาพเพื่อให้จำนวนตรงกับโจทย์ · ภาพที่ซ้ำข้าม train/val ทำให้ค่าบน validation ดีเกินจริงเล็กน้อย ให้ระบุใน `COMPARE.md`", ""]
    sizes = defaultdict(int)
    for s in ("train", "val"):
        for r in records[s]:
            sizes[f"{r['width']}×{r['height']}"] += 1
    degenerate = sum(r["degenerate"] for s in ("train", "val") for r in records[s])
    meta_bad = sum(1 for s in ("train", "val") for r in records[s] if not r["meta_size_ok"])
    L += ["## 7. ขนาดภาพและการแปลง label", "",
          "- ขนาดภาพ (อ่านจากไฟล์จริง): " + " · ".join(f"{k} = {v}" for k, v in sorted(sizes.items())),
          f"- ขนาดใน metadata ไม่ตรงกับไฟล์: {meta_bad} ภาพ",
          f"- กรอบที่ตัดออกจาก label เพราะกว้างหรือสูง ≤ 0 หลังตัดขอบภาพ: {degenerate} กรอบ (ยังนับในเฉลย)",
          "- label แบบ YOLO: `cls cx cy w h` (normalized) · กรอบ COCO `[x, y, w, h]` ถูกตัดให้อยู่ในภาพก่อนแปลง", "",
          "## 8. การตัดสินใจ", "",
          "- ไม่ถ่วงน้ำหนักคลาสเป็นค่าเริ่ม (TRAINING-RECIPE §1) · ดูผลต่อคลาสใน error analysis ของ `COMPARE.md` ก่อน",
          "- ไฟล์ข้อมูลบนเครื่องที่เช่า: `$HW_DATA/images/{train,val}/<id>.jpg` · `labels/…/<id>.txt` · `counts.jsonl` (`truth` ต่อ `id`) · `data.yaml`",
          ""]
    return "\n".join(L)


# ----------------------------------------------------------------------------- train (phase train)

def import_ultralytics(allow_other: bool = False):
    try:
        import ultralytics
    except ImportError:
        die("ultralytics is not installed: python3 train.py install")
    if ultralytics.__version__ != ULTRALYTICS_PIN and not allow_other:
        die(f"ultralytics {ultralytics.__version__} != pinned {ULTRALYTICS_PIN} (python3 train.py install)")
    try:
        from ultralytics import settings
        settings.update({"sync": False})
    except Exception:  # noqa: BLE001
        pass
    return ultralytics


class TrainRun:
    """Hooks a trainer (Ultralytics BaseTrainer, or the smoke stub) and writes the M2 files."""

    EVENTS = ("on_train_start", "on_train_batch_end", "on_fit_epoch_end", "on_train_end")

    def __init__(self, tdir: Path, ident: dict, plan: dict, base: dict, resume: bool):
        self.tdir, self.tag, self.plan, self.base = tdir, ident["tag"], plan, base
        self.seed = ident["seed"]
        self.state_path = tdir / "run" / "plan-state.json"
        self.state = read_json(self.state_path, None) if resume else None
        self.state = self.state or {"planned": plan["mode"] == "fixed", "epochs": plan["epochs_initial"],
                                    "sec_per_epoch": None, "planned_after_epoch": None,
                                    "loop_seconds_prev": 0.0, "train_seconds_prev": 0.0,
                                    "started_utc": None}
        if resume:  # a crash skips finish(): carry the crashed session's loop time into the 60-minute budget
            self.state["loop_seconds_prev"] = self.state.get("loop_seconds", self.state["loop_seconds_prev"])
            self.state["train_seconds_prev"] = max(self.state["train_seconds_prev"], self.state["loop_seconds_prev"])
        rows = read_csv(tdir / "train-log.csv") if resume else []
        self.step = int(rows[-1]["step"]) if rows else 0
        self.train_log = self.val_log = None
        self._pending, self._stepped = [], False
        # Session-local: a resumed run may legitimately start with an epoch already
        # present in the logs, but final_eval repeats the last callback in this run.
        self._last_fit_epoch = None
        self._session_loop_start = None
        self.opt_info: dict = {}

    def attach(self, add_callback) -> None:
        for ev in self.EVENTS:
            add_callback(ev, getattr(self, ev))

    def _save_state(self) -> None:
        write_json(self.state_path, self.state)

    @staticmethod
    def _batch_loss(trainer) -> float:
        v = trainer.loss_items
        v = v.sum() if hasattr(v, "sum") else sum(v)
        return float(v)

    @staticmethod
    def _main_group(trainer) -> dict:
        groups = trainer.optimizer.param_groups  # Ultralytics: [0] biases, [1] weights (decay), [2] norm weights
        return groups[1] if len(groups) > 1 else groups[0]

    def on_train_start(self, trainer) -> None:
        self.train_log = CsvAppender(self.tdir / "train-log.csv", TRAIN_LOG_HEADER)
        self.val_log = CsvAppender(self.tdir / "val-log.csv", VAL_LOG_HEADER)
        self._session_loop_start = trainer.train_time_start
        self.state["started_utc"] = self.state["started_utc"] or utc_now()
        original = trainer.optimizer_step

        def optimizer_step(*args, **kwargs):  # one train-log row per real optimizer step
            out = original(*args, **kwargs)
            self._after_optimizer_step(trainer)
            return out

        trainer.optimizer_step = optimizer_step
        g = self._main_group(trainer)
        self.opt_info = {"optimizer": type(trainer.optimizer).__name__,
                         "learning_rate": float(g.get("initial_lr", g["lr"])),
                         "accumulate": int(getattr(trainer, "accumulate", 1)),
                         "batches_per_epoch": len(trainer.train_loader)}
        self._save_state()
        self.write_config(trainer.epochs)

    def on_train_batch_end(self, trainer) -> None:
        if self._stepped:
            self._stepped = False
        else:  # gradient accumulation: this batch's loss joins the next optimizer step
            self._pending.append(self._batch_loss(trainer))

    def _after_optimizer_step(self, trainer) -> None:
        losses = self._pending + [self._batch_loss(trainer)]
        self._pending, self._stepped = [], True
        self.step += 1
        self.train_log.write([self.tag, utc_now(), self.step, trainer.epoch + 1,
                              f"{sum(losses) / len(losses):.5f}", f"{float(self._main_group(trainer)['lr']):.6g}",
                              gpu_mem_mb()])

    def on_fit_epoch_end(self, trainer) -> None:
        if self._last_fit_epoch is not None and trainer.epoch <= self._last_fit_epoch:
            return  # final_eval validates best.pt and repeats the last epoch callback
        self._last_fit_epoch = trainer.epoch
        m = getattr(trainer, "metrics", None) or {}
        val_loss = sum(float(v) for k, v in m.items() if k.startswith("val/") and k.endswith("loss"))
        map50 = m.get("metrics/mAP50(B)")
        self.val_log.write([self.tag, utc_now(), trainer.epoch + 1, self.step, f"{val_loss:.5f}",
                            "" if map50 is None else f"{float(map50):.5f}"])
        self._plan(trainer)
        self._save_state()
        draw_curves(self.tdir, self.tag)

    def _plan(self, trainer) -> None:
        p, done = self.plan, trainer.epoch + 1
        session = time.time() - self._session_loop_start
        elapsed = self.state["loop_seconds_prev"] + session
        mean = session / max(1, done - int(getattr(trainer, "start_epoch", 0)))
        self.state["loop_seconds"] = round(elapsed, 2)
        if not self.state["planned"] and done >= p["plan_after"]:
            fit = int(p["target_min"] * 60 // mean)
            n = fit
            if n < p["min_epochs"]:
                n = min(p["min_epochs"], int(p["max_loop_min"] * 60 // mean))
                info(f"WARNING: {mean:.1f} s/epoch fits only {fit} epochs in {p['target_min']} min "
                     f"(recipe minimum {p['min_epochs']}); using {n}")
            n = max(n, done)
            self._set_epochs(trainer, n)
            self.state.update(planned=True, epochs=n, sec_per_epoch=round(mean, 2), planned_after_epoch=done)
            info(f"plan: {mean:.1f} s/epoch measured over {done} epoch(s) -> epochs={n} "
                 f"(target {p['target_min']} min, cap {p['max_loop_min']} min)")
            if n - trainer.args.close_mosaic <= done:
                info("WARNING: too few epochs left for close_mosaic to trigger")
        last = float(getattr(trainer, "epoch_time", None) or mean)
        if trainer.epochs > done and elapsed + max(mean, last) * 1.05 > p["max_loop_min"] * 60:
            info(f"WARNING: next epoch would pass the {p['max_loop_min']} min cap: stopping after epoch {done}")
            trainer.stop = True
            self.state["stopped_early_after_epoch"] = done

    @staticmethod
    def _set_epochs(trainer, n: int) -> None:
        """Same re-plan Ultralytics does for `time=` (which we must not use), with our own epoch count."""
        trainer.epochs = trainer.args.epochs = n
        if hasattr(trainer, "_setup_scheduler"):
            trainer._setup_scheduler()
        else:
            from torch import optim
            from ultralytics.utils.torch_utils import one_cycle
            lrf = trainer.args.lrf
            trainer.lf = one_cycle(1, lrf, n) if trainer.args.cos_lr else (lambda x: max(1 - x / n, 0) * (1.0 - lrf) + lrf)
            trainer.scheduler = optim.lr_scheduler.LambdaLR(trainer.optimizer, lr_lambda=trainer.lf)
        trainer.scheduler.last_epoch = trainer.epoch
        if trainer.epoch + 1 >= n:
            trainer.stop = True

    def on_train_end(self, trainer) -> None:
        self.state["completed_epochs"] = trainer.epoch + 1
        self.state["ul_best_epoch"] = getattr(getattr(trainer, "stopper", None), "best_epoch", None)
        self._save_state()
        draw_curves(self.tdir, self.tag)
        for log in (self.train_log, self.val_log):
            if log:
                log.close()

    def write_config(self, epochs: int, final: bool = False) -> None:
        path = self.tdir / "train-config.json"
        old = read_json(path, {}) or {}
        cfg = {"tag": self.tag, "base_model": "yolo11s.pt", "method": "finetune", "seed": self.seed,
               "epochs": epochs, "batch_size": self.base["batch"],
               "learning_rate": self.opt_info.get("learning_rate", old.get("learning_rate")),
               "image_size": self.base["imgsz"], "gpus": 1,
               "conf_threshold": old.get("conf_threshold"), "selected_checkpoint": old.get("selected_checkpoint"),
               "imgsz": old.get("imgsz", self.base["imgsz"]), "nms_iou": old.get("nms_iou", DEFAULT_NMS_IOU)}
        cfg.update({k: v for k, v in old.items() if k not in cfg})
        cfg.update({
            "optimizer": f"auto -> {self.opt_info.get('optimizer', '?')}", "cos_lr": True, "close_mosaic": 10,
            "mixup": 0.0, "copy_paste": 0.0, "amp": self.base["amp"], "freeze": 0, "patience": self.base["patience"],
            "save_period": 1, "cache": self.base["cache"], "workers": self.base["workers"],
            "accumulate": self.opt_info.get("accumulate"), "batches_per_epoch": self.opt_info.get("batches_per_epoch"),
            "base_model_sha256": self.base["base_model_sha256"], "ultralytics": self.base["ultralytics"],
            "dataset": {"repo": HF_DATASET, "revision": HF_REVISION, "splits": {"train": 2634, "val": 458}},
            "epochs_plan": {"mode": self.plan["mode"], "target_minutes": self.plan["target_min"],
                            "max_loop_minutes": self.plan["max_loop_min"], "min_epochs": self.plan["min_epochs"],
                            "measured_after_epoch": self.state.get("planned_after_epoch"),
                            "sec_per_epoch": self.state.get("sec_per_epoch"),
                            "planned_epochs": self.state.get("epochs"),
                            "stopped_early_after_epoch": self.state.get("stopped_early_after_epoch")},
            "train_started_utc": self.state.get("started_utc"),
        })
        if final:
            cfg["train_ended_utc"] = utc_now()
        write_json(path, cfg)

    def finish(self, wall_seconds: float) -> None:
        self.state["train_seconds_prev"] = round(self.state.get("train_seconds_prev", 0.0) + wall_seconds, 2)
        self.state["loop_seconds_prev"] = self.state.get("loop_seconds", self.state["loop_seconds_prev"])
        self._save_state()
        completed = self.state.get("completed_epochs") or self.state.get("epochs")
        self.write_config(completed, final=True)
        card_path = self.tdir / "model-card.json"
        card = read_json(card_path, {}) or {}
        card.update({"tag": self.tag, "base_model": "yolo11s.pt", "train_seconds": self.state["train_seconds_prev"],
                     "best_epoch": card.get("best_epoch", self.state.get("ul_best_epoch")),
                     "files": card.get("files", [])})
        card.setdefault("selection", "pending: python3 train.py select")
        write_json(card_path, card)
        draw_curves(self.tdir, self.tag)
        info(f"training done: {completed} epochs · {self.state['train_seconds_prev']:.0f} s · "
             f"next: python3 train.py select")


def draw_curves(tdir: Path, tag: str) -> None:
    """curves.png: per-step and per-epoch train_loss + val_loss (top), val mAP50 (bottom) - no dual axis."""
    rows, vrows = read_csv(tdir / "train-log.csv"), read_csv(tdir / "val-log.csv")
    if not rows:
        return
    try:
        from matplotlib.backends.backend_agg import FigureCanvasAgg
        from matplotlib.figure import Figure
    except ImportError:
        if not getattr(draw_curves, "warned", False):
            info("WARNING: matplotlib missing, curves.png skipped")
            draw_curves.warned = True
        return
    per_epoch = defaultdict(list)
    for r in rows:
        per_epoch[int(r["epoch"])].append(float(r["train_loss"]))
    xs, ys, ex, ey = [], [], [], []
    for e in sorted(per_epoch):
        vals = per_epoch[e]
        xs += [e - 1 + (i + 1) / len(vals) for i in range(len(vals))]
        ys += vals
        ex.append(e)
        ey.append(sum(vals) / len(vals))
    vx = [int(r["epoch"]) for r in vrows]
    vl = [float(r["val_loss"]) for r in vrows]
    mx = [int(r["epoch"]) for r in vrows if r["val_metric"] not in ("", None)]
    my = [float(r["val_metric"]) for r in vrows if r["val_metric"] not in ("", None)]

    fig = Figure(figsize=(10, 6.6), dpi=110, facecolor=SURFACE)
    FigureCanvasAgg(fig)
    ax1, ax2 = fig.add_subplot(2, 1, 1), fig.add_subplot(2, 1, 2)
    for ax in (ax1, ax2):
        ax.set_facecolor(SURFACE)
        ax.grid(True, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(INK_2)
        ax.tick_params(colors=INK_2, labelsize=9)
        ax.set_xlim(0, max(ex + vx + [1]) + 0.5)
    ax1.plot(xs, ys, color=SERIES_TRAIN, linewidth=0.8, alpha=0.3, label="train_loss (per optimizer step)")
    ax1.plot(ex, ey, color=SERIES_TRAIN, linewidth=2, marker="o", markersize=6, label="train_loss (epoch mean)")
    if vx:
        ax1.plot(vx, vl, color=SERIES_VAL, linewidth=2, marker="o", markersize=6, label="val_loss")
        ax1.annotate(f"val {vl[-1]:.3f}", (vx[-1], vl[-1]), xytext=(6, 6), textcoords="offset points",
                     color=INK, fontsize=9)
    ax1.annotate(f"train {ey[-1]:.3f}", (ex[-1], ey[-1]), xytext=(6, -12), textcoords="offset points",
                 color=INK, fontsize=9)
    ax1.set_ylabel("loss (box + cls + dfl)", color=INK_2, fontsize=9)
    ax1.legend(loc="upper right", frameon=False, fontsize=9, labelcolor=INK)
    ax1.set_title(f"RoadCount · YOLO11s fine-tune · {tag}", color=INK, fontsize=11, loc="left")
    if mx:
        ax2.plot(mx, my, color=SERIES_VAL, linewidth=2, marker="o", markersize=6)
        ax2.annotate(f"{my[-1]:.3f}", (mx[-1], my[-1]), xytext=(6, -12), textcoords="offset points",
                     color=INK, fontsize=9)
    ax2.set_title("val mAP50 (Ultralytics, during training)", color=INK, fontsize=10, loc="left")
    ax2.set_xlabel("epoch", color=INK_2, fontsize=9)
    ax2.set_ylabel("mAP50", color=INK_2, fontsize=9)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor=SURFACE)
    write_bytes_atomic(tdir / "curves.png", buf.getvalue())


def cmd_train(a) -> int:
    engine = getattr(a, "_engine", "ultralytics")
    check_phase(a, {"train"})
    ident = env_identity(strict=engine == "ultralytics")
    tdir = Path(a.results) / "train"
    run_dir = tdir / "run"
    data_yaml = Path(a.data) / "data.yaml"
    if not data_yaml.exists():
        die(f"{data_yaml} not found: run `train.py prepare` in phase setup first")
    if read_csv(tdir / "train-log.csv") and not a.resume:
        die("train-log.csv already has rows: training runs once per machine; "
            "after a crash use --resume (continues from run/weights/last.pt)")
    if a.resume and not (run_dir / "weights" / "last.pt").exists():
        die(f"--resume needs {run_dir}/weights/last.pt")
    plan = {"mode": "fixed" if a.epochs else "auto", "epochs_initial": a.epochs or a.epochs_initial,
            "target_min": a.target_min, "max_loop_min": a.max_loop_min, "min_epochs": a.min_epochs,
            "plan_after": a.plan_after}
    if engine == "ultralytics":
        if not 40 <= a.target_min <= 45:
            info(f"WARNING: --target-min {a.target_min} is outside the recipe's 40-45 minutes")
        if a.max_loop_min > 55:
            die("--max-loop-min above 55 leaves no headroom for the 60-minute train phase (K5)")
    kwargs = dict(data=str(data_yaml), epochs=plan["epochs_initial"], imgsz=a.imgsz, batch=a.batch,
                  device=a.device, workers=a.workers, cache=(a.cache if a.cache != "none" else False),
                  optimizer="auto", cos_lr=True, close_mosaic=10, mixup=0.0, copy_paste=0.0, amp=not a.no_amp,
                  patience=a.patience, seed=ident["seed"], deterministic=True, save_period=1,
                  project=str(tdir), name="run", exist_ok=True, val=True, plots=True, pretrained=True)
    assert "time" not in kwargs  # Ultralytics: `time` overrides `epochs`
    base = {"batch": a.batch, "imgsz": a.imgsz, "amp": not a.no_amp, "patience": a.patience,
            "cache": kwargs["cache"], "workers": a.workers, "ultralytics": None, "base_model_sha256": None}
    if engine == "ultralytics":
        ul = import_ultralytics(a.allow_version)
        from ultralytics import YOLO
        model = YOLO(str(run_dir / "weights" / "last.pt")) if a.resume else YOLO(a.model)
        base["ultralytics"] = ul.__version__
        if not a.resume and getattr(model, "ckpt_path", None):
            base["base_model_sha256"] = sha256_file(Path(model.ckpt_path))
        run = TrainRun(tdir, ident, plan, base, a.resume)
        run.attach(model.add_callback)
        t0 = time.time()
        model.train(**({"resume": True} if a.resume else kwargs))
    else:
        base["ultralytics"] = "stub (smoke test only)"
        base["base_model_sha256"] = sha256_file(Path(a.model))
        run = TrainRun(tdir, ident, plan, base, a.resume)
        trainer = _StubTrainer(kwargs, len(list((Path(a.data) / "images" / "train").iterdir())), a.stub_sleep)
        run.attach(trainer.add_callback)
        t0 = time.time()
        trainer.train()
    run.finish(time.time() - t0)
    return 0


class _StubTrainer:
    """Smoke test only (no torch): calls the TrainRun hooks in Ultralytics' order and writes stub checkpoints."""

    def __init__(self, kw: dict, n_images: int, step_sleep: float):
        self.args = SimpleNamespace(epochs=kw["epochs"], close_mosaic=kw["close_mosaic"], lrf=0.01, cos_lr=True)
        self.epochs, self.epoch, self.start_epoch, self.stop = kw["epochs"], 0, 0, False
        self.accumulate = 2
        self.train_loader = range(max(1, math.ceil(n_images / max(1, kw["batch"]))))
        self.optimizer = SimpleNamespace(param_groups=[{"lr": 0.0, "initial_lr": 0.001429} for _ in range(3)])
        self.scheduler = SimpleNamespace(last_epoch=0)
        self.metrics, self.loss_items = {}, [0.0, 0.0, 0.0]
        self.stopper = SimpleNamespace(best_epoch=0)
        self.wdir = Path(kw["project"]) / kw["name"] / "weights"
        self.rng = random.Random(kw["seed"])
        self.sleep = step_sleep
        self.callbacks = defaultdict(list)
        self.epoch_time = None

    def add_callback(self, event: str, fn) -> None:
        self.callbacks[event].append(fn)

    def _run(self, event: str) -> None:
        for fn in self.callbacks[event]:
            fn(self)

    def _setup_scheduler(self) -> None:
        self.scheduler = SimpleNamespace(last_epoch=-1)

    def optimizer_step(self) -> None:
        pass

    def _save(self, name: str, epoch: int) -> None:
        write_bytes_atomic(self.wdir / name, json.dumps({"stub": True, "epoch": epoch}).encode())

    def train(self) -> None:
        self.wdir.mkdir(parents=True, exist_ok=True)
        self.train_time_start = time.time()
        self._run("on_train_start")
        epoch, ni, last_opt, best_fit = 0, 0, -1, -1.0
        while True:
            self.epoch, t_epoch = epoch, time.time()
            for g in self.optimizer.param_groups:
                g["lr"] = g["initial_lr"] * ((1 - math.cos(epoch * math.pi / self.epochs)) / 2 * (0.01 - 1) + 1)
            nb = len(self.train_loader)
            for i in range(nb):
                time.sleep(self.sleep)
                base = 2.6 * math.exp(-0.18 * (epoch + i / nb)) + 0.9
                self.loss_items = [base * f + self.rng.uniform(-0.05, 0.05) for f in (0.4, 0.35, 0.25)]
                if ni - last_opt >= self.accumulate:
                    self.optimizer_step()
                    last_opt = ni
                self._run("on_train_batch_end")
                ni += 1
            map50 = min(0.95, 0.35 + 0.05 * epoch + self.rng.uniform(-0.02, 0.02))
            vbase = 2.4 * math.exp(-0.15 * epoch) + 1.1
            self.metrics = {"metrics/mAP50(B)": map50, "val/box_loss": vbase * 0.4,
                            "val/cls_loss": vbase * 0.35, "val/dfl_loss": vbase * 0.25}
            self._save("last.pt", epoch)
            self._save(f"epoch{epoch}.pt", epoch)  # Ultralytics names epoch checkpoints 0-based
            if map50 > best_fit:
                best_fit, self.stopper.best_epoch = map50, epoch + 1
                self._save("best.pt", epoch)
            self.stop |= epoch + 1 >= self.epochs
            self.epoch_time = time.time() - t_epoch
            self._run("on_fit_epoch_end")
            if self.stop:
                break
            epoch += 1
        # Ultralytics final_eval invokes this again for best.pt after the loop.
        self.metrics = {"metrics/mAP50(B)": -1.0}
        self._run("on_fit_epoch_end")
        self._run("on_train_end")


# ----------------------------------------------------------------------------- select (validation only)

class UltralyticsPredictor:
    def __init__(self, a):
        import_ultralytics(a.allow_version)
        self.device, self.batch, self.half = a.device, a.batch, a.half

    def predict(self, weights: Path, kind: str, paths: list[Path], imgsz: int, iou: float) -> list[list[dict]]:
        from ultralytics import YOLO
        model = YOLO(str(weights))
        names = model.names
        mapping = COCO_BASELINE if kind == "baseline" else {i: n for i, n in names.items() if n in CLASS_NAMES}
        out = {}
        for r in model.predict(source=[str(p) for p in paths], conf=RAW_CONF_MIN, iou=iou, imgsz=imgsz,
                               device=self.device, batch=self.batch, half=self.half, max_det=300,
                               stream=True, verbose=False):
            boxes = []
            for c, cf, xy in zip(r.boxes.cls.tolist(), r.boxes.conf.tolist(), r.boxes.xyxy.tolist()):
                name, conf = mapping.get(int(c)), round(float(cf), 4)
                if name is not None and conf >= RAW_CONF_MIN:
                    boxes.append({"cls": name, "conf": conf, "xyxy": [int(round(v)) for v in xy]})
            out[Path(r.path).stem] = boxes
        del model
        if gpu_mem_mb():
            _TORCH.cuda.empty_cache()
        return [out[p.stem] for p in paths]

    @staticmethod
    def epoch_of(weights: Path):
        return None

    def export(self, src: Path, dst: Path) -> None:
        from ultralytics.utils.torch_utils import strip_optimizer
        tmp = dst.with_name(dst.name + ".tmp")
        dst.parent.mkdir(parents=True, exist_ok=True)
        strip_optimizer(str(src), str(tmp))
        os.replace(tmp, dst)

    @staticmethod
    def resolve_base(path: str) -> Path:
        from ultralytics import YOLO
        return Path(YOLO(path).ckpt_path)


class _StubPredictor:
    """Smoke test only: deterministic pseudo-detections derived from the validation labels."""

    def __init__(self, a):
        self.label_dir = Path(a.data) / "labels" / "val"

    @staticmethod
    def epoch_of(weights: Path):
        meta = json.loads(Path(weights).read_text())
        return None if meta.get("baseline") else meta["epoch"] + 1

    def predict(self, weights: Path, kind: str, paths: list[Path], imgsz: int, iou: float) -> list[list[dict]]:
        quality = 0.3 if kind == "baseline" else min(0.9, 0.4 + 0.04 * (self.epoch_of(weights) or 0))
        out = []
        for p in paths:
            rng = random.Random(f"{weights.name}:{p.stem}:{imgsz}:{iou}")
            boxes = []
            for line in (self.label_dir / f"{p.stem}.txt").read_text().split("\n"):
                if line.strip():
                    cls = CLASS_NAMES[int(line.split()[0])]
                    if kind == "baseline" and cls == "bus" and rng.random() < 0.4:
                        cls = "truck"
                    boxes.append({"cls": cls, "conf": round(min(0.999, max(0.0, rng.gauss(quality + 0.2, 0.2))), 4),
                                  "xyxy": [0, 0, 1, 1]})
            boxes += [{"cls": rng.choice(CLASS_NAMES), "conf": round(rng.uniform(0.1, 0.45), 4), "xyxy": [0, 0, 1, 1]}
                      for _ in range(rng.randint(0, 3))]
            out.append([b for b in boxes if b["conf"] >= RAW_CONF_MIN])
        return out

    @staticmethod
    def export(src: Path, dst: Path) -> None:
        copy_atomic(src, dst)

    @staticmethod
    def resolve_base(path: str) -> Path:
        return Path(path)


def load_val(a) -> tuple[list[str], list[Path], list[dict]]:
    data_root = Path(a.data)
    rows = [json.loads(line) for line in (data_root / "counts.jsonl").read_text().splitlines() if line.strip()]
    rows = [r for r in rows if r["split"] == "val"]
    split = read_json(Path(a.results) / "train" / "split.json")
    if split is not None:
        want = [(v["id"], v["sha256"]) for v in split["val"]]
        if want != [(r["id"], r["sha256"]) for r in rows]:
            die("counts.jsonl (HW_DATA) does not match results/train/split.json val: wrong --data?")
    ids = [r["id"] for r in rows]
    return ids, [data_root / r["file"] for r in rows], [{c: r[c] for c in CLASS_NAMES} for r in rows]


def sweep(name: str, epoch: int, boxes: list, truths: list, imgsz: int, iou: float) -> list[dict]:
    rows = []
    for thr in CONF_GRID:
        answers = [count_answer({"boxes": b, "conf_threshold": thr}) for b in boxes]
        rows.append({"checkpoint": name, "epoch": epoch, "conf_threshold": thr, "imgsz": imgsz, "nms_iou": iou,
                     "sa": status_agreement_x10(answers, truths),
                     "wape": {c: wape_x10(answers, truths, c) for c in CLASS_NAMES},
                     "wape_all": wape_x10(answers, truths, "all")})
    return rows


def pick(rows: list[dict]) -> dict:
    """Highest status_agreement -> lower pooled WAPE -> later epoch -> epochN.pt over best.pt -> middle conf of a tie."""
    def key(r):
        return r["sa"], -(r["wape_all"] if r["wape_all"] is not None else 10 ** 9), r["epoch"]
    top = max(key(r) for r in rows)
    tied = [r for r in rows if key(r) == top]
    name = sorted({r["checkpoint"] for r in tied}, key=lambda n: (n == "best.pt", n))[0]
    tied = sorted((r for r in tied if r["checkpoint"] == name), key=lambda r: r["conf_threshold"])
    return tied[(len(tied) - 1) // 2]


def cmd_select(a) -> int:
    engine = getattr(a, "_engine", "ultralytics")
    check_phase(a, {"train", "eval"})
    ident = env_identity(strict=engine == "ultralytics")
    tdir = Path(a.results) / "train"
    wdir = tdir / "run" / "weights"
    pred = UltralyticsPredictor(a) if engine == "ultralytics" else _StubPredictor(a)
    state = read_json(tdir / "run" / "plan-state.json", {}) or {}
    ids, paths, truths = load_val(a)
    info(f"validation: {len(ids)} images")

    epochs = []
    for p in wdir.glob("epoch*.pt"):
        m = re.fullmatch(r"epoch(\d+)\.pt", p.name)
        if m:
            epochs.append((int(m.group(1)) + 1, p))  # epoch{0-based}.pt -> 1-based epoch
    epochs = sorted(epochs)[-a.last_k:]
    if not epochs:
        die(f"no epoch*.pt in {wdir} (save_period=1)")
    models = [(p.name, ep, p, "trained") for ep, p in epochs]
    if (wdir / "best.pt").exists():
        best_ep = pred.epoch_of(wdir / "best.pt") or state.get("ul_best_epoch") or 0
        models.append(("best.pt", int(best_ep), wdir / "best.pt", "trained"))
    base_path = pred.resolve_base(a.baseline_model)
    baseline = ("baseline", 0, base_path, "baseline")

    imgsz_list, iou_list = a.imgsz, a.nms_iou
    default_cfg = (imgsz_list[0], iou_list[0])
    cache_dir = tdir / "run" / "select-raw"
    results: dict[tuple, list[dict]] = {}
    raw_cache: dict[tuple, list] = {}

    def evaluate(model, cfg):
        name, ep, path, kind = model
        key = (name, cfg)
        if key in results:
            return results[key]
        cache = cache_dir / f"{Path(name).stem}__imgsz{cfg[0]}__iou{cfg[1]:.2f}.jsonl"
        cached = [json.loads(x) for x in cache.read_text().splitlines()] if cache.exists() else []
        if [c["id"] for c in cached] == ids:
            boxes = [c["boxes"] for c in cached]
        else:
            t0 = time.time()
            boxes = pred.predict(path, kind, paths, cfg[0], cfg[1])
            write_text_if_changed(cache, "".join(json.dumps({"id": i, "boxes": b}) + "\n" for i, b in zip(ids, boxes)))
            info(f"  {name} imgsz={cfg[0]} iou={cfg[1]}: {time.time() - t0:.1f} s")
        raw_cache[key] = boxes
        results[key] = sweep(name, ep, boxes, truths, cfg[0], cfg[1])
        write_sweep(tdir / "select-sweep.csv", results)
        return results[key]

    for m in models + [baseline]:
        evaluate(m, default_cfg)
    sel = pick([r for m in models for r in results[(m[0], default_cfg)]])
    info(f"default imgsz/iou: {sel['checkpoint']} conf={sel['conf_threshold']} status_agreement={fmt_x10(sel['sa'])}")
    alternates = [(s, i) for s in imgsz_list for i in iou_list if (s, i) != default_cfg]
    if alternates:
        sel_model = next(m for m in models if m[0] == sel["checkpoint"])
        alt_rows = []
        for cfg in alternates:
            alt_rows += evaluate(sel_model, cfg)
            evaluate(baseline, cfg)  # baseline is always reported with the same settings
        alt = pick(alt_rows)
        if alt["sa"] - sel["sa"] >= 10:  # recipe: change the default only for >= 1.0 point
            info(f"adopt imgsz={alt['imgsz']} nms_iou={alt['nms_iou']}: {fmt_x10(alt['sa'])} vs {fmt_x10(sel['sa'])}")
            sel = alt
        else:
            info(f"keep imgsz={default_cfg[0]} nms_iou={default_cfg[1]} (best alternate {fmt_x10(alt['sa'])})")
    cfg = (sel["imgsz"], sel["nms_iou"])
    base_row = next(r for r in results[("baseline", cfg)] if r["conf_threshold"] == sel["conf_threshold"])
    sel_model = next(m for m in models if m[0] == sel["checkpoint"])

    weights_out = tdir / "weights"
    pred.export(sel_model[2], weights_out / "best.pt")
    copy_atomic(base_path, weights_out / "baseline.pt")
    files = [{"name": n, "sha256": sha256_file(weights_out / n), "bytes": (weights_out / n).stat().st_size}
             for n in ("best.pt", "baseline.pt")]

    cfg_path = tdir / "train-config.json"
    tc = read_json(cfg_path, {}) or {}
    tc.update({"conf_threshold": sel["conf_threshold"],
               "selected_checkpoint": f"run/weights/{sel['checkpoint']}", "selected_epoch": sel["epoch"],
               "imgsz": sel["imgsz"], "nms_iou": sel["nms_iou"],
               "selection": {"metric": "status_agreement (R1-R3 + G7) on validation", "n_val": len(ids),
                             "checkpoints": [m[0] for m in models], "conf_grid": [CONF_GRID[0], CONF_GRID[-1], 0.05],
                             "trained_status_agreement": sel["sa"] / 10,
                             "baseline_status_agreement": base_row["sa"] / 10,
                             "sweep_file": "select-sweep.csv"}})
    tc.setdefault("tag", ident["tag"])
    write_json(cfg_path, tc)
    card_path = tdir / "model-card.json"
    card = read_json(card_path, {}) or {}
    card.update({"tag": ident["tag"], "base_model": "yolo11s.pt", "train_seconds": card.get("train_seconds", state.get("train_seconds_prev")),
                 "best_epoch": sel["epoch"], "files": files, "selected_checkpoint": tc["selected_checkpoint"],
                 "selection": "status_agreement on validation (train.py select)"})
    write_json(card_path, card)

    def view(r):
        return {"checkpoint": r["checkpoint"], "epoch": r["epoch"], "conf_threshold": r["conf_threshold"],
                "imgsz": r["imgsz"], "nms_iou": r["nms_iou"], "status_agreement": r["sa"] / 10,
                "wape_car": fmt_x10(r["wape"]["car"]), "wape_bus": fmt_x10(r["wape"]["bus"]),
                "wape_truck": fmt_x10(r["wape"]["truck"]), "wape_all": fmt_x10(r["wape_all"])}

    trained_rows = [r for (n, _), rs in results.items() if n != "baseline" for r in rs]
    top = sorted(trained_rows, key=lambda r: (-r["sa"], r["wape_all"] or 0, -r["epoch"]))[:10]
    write_json(tdir / "select-summary.json", {
        "tag": ident["tag"], "selected": view(sel), "baseline_same_settings": view(base_row),
        "delta_points": (sel["sa"] - base_row["sa"]) / 10, "top10": [view(r) for r in top],
        "raw_cache": "run/select-raw/<checkpoint>__imgsz<imgsz>__iou<iou>.jsonl"})
    info(f"selected {tc['selected_checkpoint']} (epoch {sel['epoch']}) conf={sel['conf_threshold']} "
         f"imgsz={sel['imgsz']} nms_iou={sel['nms_iou']} · val status_agreement trained {fmt_x10(sel['sa'])} "
         f"vs baseline {fmt_x10(base_row['sa'])} · weights/best.pt sha256 {files[0]['sha256'][:12]}")
    return 0


def write_sweep(path: Path, results: dict) -> None:
    rows = sorted((r for rs in results.values() for r in rs),
                  key=lambda r: (r["imgsz"], r["nms_iou"], r["checkpoint"] != "baseline", r["epoch"],
                                 r["checkpoint"], r["conf_threshold"]))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(SWEEP_HEADER)
    for r in rows:
        w.writerow([r["checkpoint"], r["epoch"], f"{r['conf_threshold']:.2f}", r["imgsz"], r["nms_iou"],
                    fmt_x10(r["sa"]), fmt_x10(r["wape"]["car"]), fmt_x10(r["wape"]["bus"]), fmt_x10(r["wape"]["truck"])])
    write_text_if_changed(path, buf.getvalue())


# ----------------------------------------------------------------------------- install / check

def cmd_install(a) -> int:
    cmds = [[sys.executable, "-m", "pip", "install", *PIP_PACKAGES]]
    if a.apt:
        cmds = [["apt-get", "update"], ["apt-get", "install", "-y", "--no-install-recommends", *APT_PACKAGES]] + cmds
    for c in cmds:
        print("$ " + " ".join(c), flush=True)
        if not a.dry_run:
            subprocess.run(c, check=True)
    return 0 if a.dry_run else cmd_check(a)


def cmd_check(a) -> int:
    report, problems = {"python": sys.version.split()[0]}, []
    for mod in ("ultralytics", "torch", "polars", "scipy", "cv2", "matplotlib", "PIL", "yaml"):
        try:
            report[mod] = getattr(importlib.import_module(mod), "__version__", "ok")
        except Exception as e:  # noqa: BLE001
            report[mod] = f"MISSING ({e.__class__.__name__})"
            problems.append(mod + (" (apt-get install libgl1 libglib2.0-0)" if mod == "cv2" else ""))
    if report["ultralytics"] != ULTRALYTICS_PIN and "ultralytics" not in problems:
        problems.append(f"ultralytics {report['ultralytics']} != {ULTRALYTICS_PIN}")
    if "torch" not in problems:
        import torch
        n = torch.cuda.device_count() if torch.cuda.is_available() else 0
        report["cuda"] = {"available": torch.cuda.is_available(), "device_count": n,
                          "devices": [torch.cuda.get_device_name(i) for i in range(n)]}
        if a.require_cuda and not n:
            problems.append("CUDA not available")
    nonce_set = bool(os.environ.get("NONCE"))
    try:
        ident = env_identity(strict=True)
        report["identity"] = {"tag": ident["tag"], "seed": ident["seed"], "nonce_in_env": nonce_set}
    except SystemExit:
        report["identity"] = "invalid (see message above)"
        problems.append("identity")
    if a.fetch_weights and "ultralytics" not in problems:
        p = UltralyticsPredictor.resolve_base(a.model)
        report["base_model"] = {"path": str(p), "sha256": sha256_file(p)}
        UltralyticsPredictor.resolve_base("yolo11n.pt")  # used by Ultralytics' AMP check: fetch it outside phase train
    data_yaml = Path(a.data) / "data.yaml"
    report["data_yaml"] = str(data_yaml) if data_yaml.exists() else "missing (run prepare)"
    report["vectors"] = "pass" if not run_vectors(quiet=True)[1] else "FAIL"
    print(json.dumps(report, indent=2, ensure_ascii=False))
    for p in problems:
        info("PROBLEM: " + p)
    return 1 if problems else 0


# ----------------------------------------------------------------------------- smoke test (local CPU)

def cmd_smoke(a) -> int:
    have_ul = importlib.util.find_spec("ultralytics") is not None
    engine = a.engine if a.engine != "auto" else ("ultralytics" if have_ul else "stub")
    tmp = Path(tempfile.mkdtemp(prefix="roadcount-smoke-"))
    results, data = tmp / "results", tmp / "data"
    # smoke identity only: a throw-away nonce set in this process's env, so the env-only code path is exercised
    dummy_nonce = "smk" + hashlib.sha256(str(time.time()).encode()).hexdigest()[:9]
    os.environ.update({"NONCE": dummy_nonce, "STUDENT_TAG": "hw-12a-" + dummy_nonce[:6]})
    os.environ.pop("SEED", None)
    tag, seed = os.environ["STUDENT_TAG"], seed_from_nonce(dummy_nonce)
    checks: list[tuple[str, bool, str]] = []
    skipped: list[str] = []

    def ok(name, cond, detail=""):
        checks.append((name, bool(cond), detail))
        info(f"{'PASS' if cond else 'FAIL'} {name}{' - ' + detail if detail else ''}")

    def skip(name, why):
        skipped.append(name)
        info(f"SKIP {name} - {why}")

    def cli(*argv, engine_override=None):
        ns = build_parser().parse_args(list(argv))
        if engine_override:
            ns._engine = engine_override
        try:
            return ns.func(ns)
        except SystemExit as e:
            return e.code if isinstance(e.code, int) else 1

    n_train, n_val = 16, 4
    common = ["--results", str(results), "--data", str(data), "--ignore-phase"]
    info(f"smoke: engine={engine} source={a.source} dir={tmp}")
    if engine == "stub":
        info("NOTE: ultralytics/torch not installed -> stub engine (same TrainRun hooks); "
             "the Ultralytics path is not exercised by this run")
    ok("selftest vectors", cli("selftest") == 0)
    ok("prepare", cli("prepare", *common, "--source", a.source, "--limit-train", str(n_train),
                      "--limit-val", str(n_val), "--allow-count-mismatch") == 0)
    split = read_json(results / "train" / "split.json", {}) or {}
    ok("split.json counts", len(split.get("train", [])) == n_train and len(split.get("val", [])) == n_val,
       f"{len(split.get('train', []))}/{len(split.get('val', []))}")
    files = {json.loads(x)["id"]: json.loads(x) for x in (data / "counts.jsonl").read_text().splitlines()}
    ok("split.json sha256 = image files", all(sha256_file(data / files[e["id"]]["file"]) == e["sha256"]
                                             for s in ("train", "val") for e in split.get(s, [])))
    ok("class-map.json = CONTRACT", read_json(results / "train" / "class-map.json") == class_map())
    card = (results / "train" / "DATA-CARD.md").read_text(encoding="utf-8")
    ok("DATA-CARD.md", "## 3." in card and "ไม่ดาวน์โหลด/ไม่ใช้ split `test`" in card)
    ok("prepare re-run keeps files", cli("prepare", *common, "--source", a.source, "--limit-train", str(n_train),
                                         "--limit-val", str(n_val), "--allow-count-mismatch") == 0
       and read_json(results / "train" / "split.json") == split)

    if engine == "stub":
        base_model = tmp / "yolo11s.pt"
        base_model.write_text(json.dumps({"stub": True, "baseline": True}))
        train_args = ["--model", str(base_model), "--batch", "4", "--device", "cpu", "--workers", "0",
                      "--cache", "none", "--epochs-initial", "30", "--target-min", "0.05",
                      "--max-loop-min", "0.5", "--min-epochs", "3", "--plan-after", "1", "--stub-sleep", "0.03"]
        sel_args = ["--baseline-model", str(base_model), "--device", "cpu"]
    else:
        base_model = Path(a.model)
        train_args = ["--model", str(base_model), "--batch", "4", "--device", "cpu", "--workers", "0",
                      "--cache", "none", "--epochs", "2", "--imgsz", str(a.imgsz), "--target-min", "42"]
        sel_args = ["--baseline-model", str(base_model), "--device", "cpu", "--batch", "4",
                    "--imgsz", str(a.imgsz), "--last-k", "2"]
    t0 = time.time()
    ok("train", cli("train", *common, *train_args, engine_override=engine) == 0, f"{time.time() - t0:.1f} s")
    tdir = results / "train"
    tl, vl = read_csv(tdir / "train-log.csv"), read_csv(tdir / "val-log.csv")
    with open(tdir / "train-log.csv", encoding="utf-8") as f:
        header = f.readline().strip()
    ok("train-log.csv header", header == ",".join(TRAIN_LOG_HEADER))
    ok("train-log.csv rows", len(tl) > 0 and [int(r["step"]) for r in tl] == list(range(1, len(tl) + 1))
       and all(r["tag"] == tag for r in tl), f"{len(tl)} optimizer steps")
    iso = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z$")
    ok("train-log.csv ts_utc", all(iso.match(r["ts_utc"]) for r in tl)
       and [r["ts_utc"] for r in tl] == sorted(r["ts_utc"] for r in tl))
    tc = read_json(tdir / "train-config.json", {}) or {}
    epochs = tc.get("epochs")
    with open(tdir / "val-log.csv", encoding="utf-8") as f:
        vheader = f.readline().strip()
    state = read_json(tdir / "run" / "plan-state.json", {}) or {}
    ok("val-log.csv", vheader == ",".join(VAL_LOG_HEADER) and [int(r["epoch"]) for r in vl] == list(range(1, (epochs or 0) + 1))
       and all(r["tag"] == tag and r["val_metric"] != "-1.00000" for r in vl)
       and state.get("completed_epochs") == epochs, f"{len(vl)} epochs; completed={state.get('completed_epochs')}")
    need = ["tag", "base_model", "method", "seed", "epochs", "batch_size", "learning_rate", "image_size", "gpus",
            "conf_threshold", "selected_checkpoint"]
    ok("train-config.json schema", all(k in tc for k in need) and tc["seed"] == seed and tc["method"] == "finetune"
       and tc["gpus"] == 1 and "time" not in tc and tc["tag"] == tag)
    if engine == "stub":
        plan = tc.get("epochs_plan", {})
        ok("epochs planned from measured s/epoch", plan.get("sec_per_epoch") and plan.get("planned_epochs") == epochs
           and epochs != 30, f"{plan.get('sec_per_epoch')} s/epoch -> {epochs} epochs")
    mc = read_json(tdir / "model-card.json", {}) or {}
    ok("model-card.json (provisional)", all(k in mc for k in ("tag", "base_model", "train_seconds", "best_epoch", "files")))
    if importlib.util.find_spec("matplotlib") is None:
        skip("curves.png", "matplotlib not installed here (it comes with ultralytics on the rented machine)")
    else:
        ok("curves.png", (tdir / "curves.png").exists()
           and (tdir / "curves.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n")
    ckpts = sorted((tdir / "run" / "weights").glob("epoch*.pt"))
    ok("save_period=1 checkpoints", len(ckpts) == epochs, f"{len(ckpts)} epoch*.pt")
    ok("second train refused (runs once)", cli("train", *common, *train_args, engine_override=engine) != 0)

    ok("select", cli("select", *common, *sel_args, engine_override=engine) == 0)
    sw = read_csv(tdir / "select-sweep.csv")
    with open(tdir / "select-sweep.csv", encoding="utf-8") as f:
        sheader = f.readline().strip()
    n_models = min(8 if engine == "stub" else 2, epochs or 0) + 1 + 1  # last-k + best.pt + baseline
    ok("select-sweep.csv", sheader == ",".join(SWEEP_HEADER) and len(sw) == n_models * len(CONF_GRID),
       f"{len(sw)} rows")
    tc = read_json(tdir / "train-config.json", {}) or {}
    ok("train-config.json selection", tc.get("conf_threshold") in CONF_GRID
       and (tdir / tc.get("selected_checkpoint", "-")).exists(),
       f"{tc.get('selected_checkpoint')} conf={tc.get('conf_threshold')}")
    mc = read_json(tdir / "model-card.json", {}) or {}
    ok("model-card.json files sha256", mc.get("files") and all(
        sha256_file(tdir / "weights" / f["name"]) == f["sha256"] and (tdir / "weights" / f["name"]).stat().st_size == f["bytes"]
        for f in mc["files"]) and mc.get("best_epoch") == tc.get("selected_epoch"))
    # raw -> answer -> status_agreement recomputed independently of the sweep code path
    ids, _, truths = load_val(SimpleNamespace(data=str(data), results=str(results)))
    name = Path(tc["selected_checkpoint"]).stem
    cache = tdir / "run" / "select-raw" / f"{name}__imgsz{tc['imgsz']}__iou{tc['nms_iou']:.2f}.jsonl"
    raws = [{"boxes": json.loads(x)["boxes"], "conf_threshold": tc["conf_threshold"]} for x in cache.read_text().splitlines()]
    again = status_agreement([count_answer(r) for r in raws], truths)
    row = next(r for r in sw if r["checkpoint"] == f"{name}.pt" and float(r["conf_threshold"]) == tc["conf_threshold"]
               and int(r["imgsz"]) == tc["imgsz"])
    ok("raw -> answer recomputes sweep value", f"{again:.1f}" == row["status_agreement"], f"{again:.1f}")
    best = tdir / "weights" / "best.pt"
    if engine == "stub":
        loaded = json.loads(best.read_text())
        ok("checkpoint save/load", loaded.get("epoch", -1) + 1 == tc["selected_epoch"])
    else:
        from ultralytics import YOLO
        r = YOLO(str(best)).predict(str(next((data / "images" / "val").iterdir())), conf=0.1, imgsz=a.imgsz,
                                    device="cpu", verbose=False)
        ok("checkpoint save/load", len(r) == 1 and set(YOLO(str(best)).names.values()) == set(CLASS_NAMES))
    leaked = [str(p.relative_to(tmp)) for p in tmp.rglob("*") if p.is_file() and dummy_nonce.encode() in p.read_bytes()]
    ok("NONCE never written to any file", not leaked, ", ".join(leaked[:3]))

    failed = [c for c in checks if not c[1]]
    info(f"smoke {'PASS' if not failed else 'FAIL'}: {len(checks) - len(failed)}/{len(checks)} checks"
         f"{f' ({len(skipped)} skipped: ' + ', '.join(skipped) + ')' if skipped else ''} · engine={engine}"
         f" · source={a.source}" + (" (synthetic images, not real data)" if a.source == "synthetic" else ""))
    if a.keep:
        info(f"kept {tmp}")
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    return 1 if failed else 0


# ----------------------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="RoadCount YOLO11s: prepare / train / select (TRAINING-RECIPE.md)",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def paths(p):
        p.add_argument("--results", default=default_results(), help="results dir (env HW_RESULTS, default ~/hw/results)")
        p.add_argument("--data", default=default_data(), help="YOLO dataset dir (env HW_DATA, default ~/hw/data/roadcount)")
        p.add_argument("--phase-file", default=default_phase_file(), help="recorder phase file (env HW_PHASE_FILE)")
        p.add_argument("--ignore-phase", action="store_true", help="skip the phase check (off the rented machine only)")

    p = sub.add_parser("install", help="pip install the pinned stack (+ --apt for libgl1 libglib2.0-0)")
    paths(p)
    p.add_argument("--apt", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--require-cuda", action="store_true")
    p.add_argument("--fetch-weights", action="store_true")
    p.add_argument("--model", default="yolo11s.pt")
    p.set_defaults(func=cmd_install)

    p = sub.add_parser("check", help="verify versions, imports, CUDA and identity")
    paths(p)
    p.add_argument("--require-cuda", action="store_true")
    p.add_argument("--fetch-weights", action="store_true", help="download/locate yolo11s.pt and print its sha256")
    p.add_argument("--model", default="yolo11s.pt")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("class-map", help="write results/train/class-map.json")
    paths(p)
    p.set_defaults(func=cmd_class_map)

    p = sub.add_parser("prepare", help="dataset -> YOLO layout + split.json + DATA-CARD.md (phase setup)")
    paths(p)
    p.add_argument("--source", choices=["hf", "parquet-dir", "hf-rows", "synthetic"], default="hf",
                   help="hf = pinned parquet of train+validation (default) · hf-rows / synthetic = smoke only")
    p.add_argument("--parquet-dir")
    p.add_argument("--limit-train", type=int, default=16)
    p.add_argument("--limit-val", type=int, default=4)
    p.add_argument("--synthetic-seed", type=int, default=12)
    p.add_argument("--allow-count-mismatch", action="store_true", help="smoke only: skip the 2634/458 check")
    p.set_defaults(func=cmd_prepare)

    p = sub.add_parser("train", help="fine-tune yolo11s.pt once (phase train)")
    paths(p)
    p.add_argument("--model", default="yolo11s.pt")
    p.add_argument("--epochs", type=int, default=0, help="fixed epochs (default 0 = plan from measured s/epoch)")
    p.add_argument("--epochs-initial", type=int, default=60, help="nominal epochs until the plan is made")
    p.add_argument("--target-min", type=float, default=42.0, help="training-loop budget in minutes (recipe 40-45)")
    p.add_argument("--max-loop-min", type=float, default=50.0, help="hard cap: stop before an epoch would pass it")
    p.add_argument("--min-epochs", type=int, default=25)
    p.add_argument("--plan-after", type=int, default=2, help="epochs to time before fixing the epoch count")
    p.add_argument("--imgsz", type=int, default=DEFAULT_IMGSZ)
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--device", default="0")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--cache", default="ram", choices=["ram", "disk", "none"])
    p.add_argument("--patience", type=int, default=1000, help="early stopping off (larger than epochs)")
    p.add_argument("--no-amp", action="store_true")
    p.add_argument("--resume", action="store_true", help="continue after a crash from run/weights/last.pt")
    p.add_argument("--allow-version", action="store_true", help="accept an ultralytics version other than the pin")
    p.add_argument("--stub-sleep", type=float, default=0.03, help=argparse.SUPPRESS)
    p.set_defaults(func=cmd_train)

    p = sub.add_parser("select", help="checkpoint x conf sweep on validation by status_agreement")
    paths(p)
    p.add_argument("--last-k", type=int, default=8, help="last K epoch checkpoints (+ best.pt)")
    p.add_argument("--imgsz", type=int, nargs="+", default=[DEFAULT_IMGSZ], help="first = default, e.g. 640 800")
    p.add_argument("--nms-iou", type=float, nargs="+", default=[DEFAULT_NMS_IOU], help="first = default, e.g. 0.7 0.6 0.5")
    p.add_argument("--baseline-model", default="yolo11s.pt")
    p.add_argument("--device", default="0")
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--half", action="store_true", help="fp16 inference (serve must then use the same)")
    p.add_argument("--allow-version", action="store_true")
    p.set_defaults(func=cmd_select)

    p = sub.add_parser("selftest", help="rules/metrics vs CONTRACT §8.3 vectors")
    p.set_defaults(func=cmd_selftest)

    p = sub.add_parser("smoke", help="CPU smoke test on 20 images in a temp dir")
    p.add_argument("--engine", choices=["auto", "ultralytics", "stub"], default="auto")
    p.add_argument("--source", choices=["synthetic", "hf-rows"], default="synthetic",
                   help="synthetic images (default) or 16+4 real rows via the HF rows API")
    p.add_argument("--model", default="yolo11s.pt", help="ultralytics engine only")
    p.add_argument("--imgsz", type=int, default=320, help="ultralytics engine only")
    p.add_argument("--keep", action="store_true")
    p.set_defaults(func=cmd_smoke)
    return ap


def main(argv=None) -> int:
    ns = build_parser().parse_args(argv)
    return ns.func(ns)


if __name__ == "__main__":
    sys.exit(main())
