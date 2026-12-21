"""Quality metrics of PROBLEM.md §6 (CONTRACT §8.2 scope `metric`), stdlib only.

status_agreement: share of images whose status from `answer` (R1-R3 + G7, no R4) equals the status from
the truth. wape_<cls>: sum |answer - truth| / sum truth x 100 over all images. Both are rounded to one
decimal half-up with integer arithmetic. A null `answer` never agrees and counts as 0 for every class.
"""
from __future__ import annotations

from rules import CLASSES, status_from_counts

ZERO = {"car": 0, "bus": 0, "truck": 0}


def pct_x10(num: int, den: int) -> int:
    """round(num / den * 100, 1) half-up, as an integer number of tenths."""
    return (num * 2000 + den) // (2 * den)


def _check(answers, truths) -> None:
    if len(answers) != len(truths):
        raise ValueError("answers and truths differ in length")


def status_agreement_x10(answers, truths):
    _check(answers, truths)
    if not truths:
        return None
    hit = sum(1 for a, t in zip(answers, truths) if a is not None and status_from_counts(a) == status_from_counts(t))
    return pct_x10(hit, len(truths))


def wape_x10(answers, truths, cls):
    """WAPE of one class; cls == "all" pools the three classes. None when the truth total is 0."""
    _check(answers, truths)
    classes = CLASSES if cls == "all" else (cls,)
    num = sum(abs((a or ZERO)[c] - t[c]) for a, t in zip(answers, truths) for c in classes)
    den = sum(t[c] for t in truths for c in classes)
    return None if den == 0 else pct_x10(num, den)


def _x10_to_float(x10):
    return None if x10 is None else x10 / 10


def status_agreement(answers, truths):
    return _x10_to_float(status_agreement_x10(answers, truths))


def wape(answers, truths, cls):
    return _x10_to_float(wape_x10(answers, truths, cls))


def fmt1(v) -> str:
    """One decimal as text; accepts a float from status_agreement/wape or None."""
    return "NA" if v is None else f"{v:.1f}"


def summarize(rows) -> dict:
    """Metrics of prediction rows that carry `truth` (val_predictions.jsonl, one model at a time)."""
    answers = [r.get("answer") for r in rows]
    truths = [r["truth"] for r in rows]
    return {"n": len(rows), "errors": sum(1 for r in rows if r.get("answer") is None),
            "status_agreement": status_agreement(answers, truths),
            **{f"wape_{c}": wape(answers, truths, c) for c in CLASSES},
            "wape_all": wape(answers, truths, "all")}
