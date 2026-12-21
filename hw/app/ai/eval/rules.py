"""Python mirror of hw/app/web/lib/rules.mjs (CONTRACT §8.1) — correct rules only, stdlib only.

Every function takes its arguments positionally in the same order as the JS export and returns
values with the same snake_case keys, so hw/test/vectors/rules-vectors.json runs unchanged on both.
"""
from __future__ import annotations

import math
import re
from datetime import datetime, timedelta, timezone

LIMITS = {"BATCH_MIN": 1, "BATCH_MAX": 30, "FILE_MAX_BYTES": 5242880, "URGENT_MAX": 5, "URGENT_STREAK_MAX": 4,
          "MAX_ATTEMPTS": 3, "ATTEMPT_TIMEOUT_MS": 60000, "PENDING_CAP": 200, "RETRY_AFTER_MIN_S": 60,
          "REASON_MIN": 10, "SHORT_SIDE_MIN": 320, "OK_RATE_RED_X10": 700, "UPSTREAM_STALE_MS": 30000}
CLASSES = ("car", "bus", "truck")
STATUS_PRIORITY = ("INVALID", "ALERT", "WARN", "OK")
# String.prototype.trim(): ECMAScript WhiteSpace + LineTerminator (Python's strip() misses U+FEFF).
_JS_SPACE = "\t\n\v\f\r              " \
            "    　﻿"


def _success() -> dict:
    return {"ok": True, "code": None}


def _failure(code: str) -> dict:
    return {"ok": False, "code": code}


def js_round(v) -> int:
    """Math.round: half rounds towards +infinity (Python's round() is half-to-even)."""
    return math.floor(float(v) + 0.5)


def count_answer(raw: dict) -> dict:
    counts = {"car": 0, "bus": 0, "truck": 0}
    threshold = js_round(raw["conf_threshold"] * 10000)
    for box in raw["boxes"]:
        if box.get("cls") in counts and js_round(box["conf"] * 10000) >= threshold:
            counts[box["cls"]] += 1
    return counts


def _total(a: dict) -> int:
    return a["car"] + a["bus"] + a["truck"]


def r1(a: dict) -> str:
    t = _total(a)
    return "OK" if t <= 15 else "WARN" if t <= 30 else "ALERT"


def r2(a: dict):
    t = _total(a)
    return "WARN" if t >= 1 and (a["bus"] + a["truck"]) * 100 > 40 * t else None


def r3(a: dict):
    return "ALERT" if a["truck"] >= 8 else None


def r4(width, height):
    return "INVALID" if width is None or height is None or min(width, height) < LIMITS["SHORT_SIDE_MIN"] else None


def g7_pick(statuses):
    return next((s for s in STATUS_PRIORITY if s in statuses), None)


def status_from_counts(a: dict):
    return g7_pick([r1(a), r2(a), r3(a)])


def decide_status(a: dict, width, height):
    return g7_pick([r1(a), r2(a), r3(a), r4(width, height)])


def g1_batch_size(n) -> dict:
    return _failure("G1_EMPTY") if n < 1 else _failure("G1_TOO_MANY") if n > 30 else _success()


def g2_item(name, nbytes, magic_hex) -> dict:
    extension = re.search(r"\.(?:jpe?g|png)\Z", name, re.IGNORECASE) is not None
    magic = isinstance(magic_hex, str) and (re.match(r"ffd8ff", magic_hex, re.IGNORECASE) is not None
                                            or re.match(r"89504e470d0a1a0a", magic_hex, re.IGNORECASE) is not None)
    if not extension or not magic:
        return _failure("G2_TYPE")
    return _failure("G2_SIZE") if nbytes > LIMITS["FILE_MAX_BYTES"] else _success()


def g3_urgent(n, urgent) -> dict:
    return _failure("G3_URGENT_LIMIT") if urgent and n > 5 else _success()


def g4_next(urgent_waiting, normal_waiting, streak) -> dict:
    if urgent_waiting and (not normal_waiting or streak < 4):
        return {"pick": "urgent", "urgent_streak": streak + 1}
    if normal_waiting:
        return {"pick": "normal", "urgent_streak": 0}
    return {"pick": None, "urgent_streak": streak}


def g4_sequence(queue, initial_streak) -> list:
    urgent = [x for x in queue if x["urgent"]]
    normal = [x for x in queue if not x["urgent"]]
    result, streak = [], initial_streak
    while urgent or normal:
        nxt = g4_next(len(urgent) > 0, len(normal) > 0, streak)
        streak = nxt["urgent_streak"]
        result.append((urgent if nxt["pick"] == "urgent" else normal).pop(0)["id"])
    return result


def g5_after_attempt(attempt, ok) -> str:
    return "SUCCESS" if ok else "RETRY" if attempt < 3 else "ERROR"


def g6_check(pending, n, urgent) -> dict:
    if urgent or pending + n <= 200:
        return {"ok": True, "http": 201, "retry_after": None}
    return {"ok": False, "http": 429, "retry_after": max(60, math.ceil((pending + n - 200) / 8) * 60)}


def code_point_length(s: str) -> int:
    return len(s.strip(_JS_SPACE))


def g8_reason(reason, role) -> dict:
    if role != "reviewer":
        return _failure("G8_FORBIDDEN")
    return _failure("G8_REASON_SHORT") if code_point_length(reason) < 10 else _success()


def g9_ok_rate(ok, warn, alert) -> dict:
    d = ok + warn + alert
    if not d:
        return {"x10": None, "text": "NA"}
    x10 = (ok * 2000 + d) // (2 * d)
    return {"x10": x10, "text": f"{x10 // 10}.{x10 % 10}"}


def g10_alert(x10) -> str:
    return "red" if x10 is not None and x10 < 700 else "none"


_G11_COLUMNS = ("date", "unit", "total", "ok", "warn", "alert", "invalid", "error", "ok_rate")


def _js_string(v) -> str:
    """String(v ?? '') for the JSON value types that reach g11_row."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def g11_header() -> str:
    return ",".join(_G11_COLUMNS)


def g11_row(row: dict) -> str:
    out = []
    for k in _G11_COLUMNS:
        s = _js_string(row.get(k))
        out.append('"' + s.replace('"', '""') + '"' if re.search(r'[",\r\n]', s) else s)
    return ",".join(out)


_G12 = {"staff": ("submit", "view_results"),
        "reviewer": ("view_results", "view_all_units", "override", "view_report"),
        "admin": ("view_telemetry",)}


def g12_can(role, action) -> bool:
    return action in _G12.get(role, ())


def bangkok_date(iso_utc: str) -> str:
    t = datetime.fromisoformat(iso_utc.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (t.astimezone(timezone.utc) + timedelta(hours=7)).strftime("%Y-%m-%d")


def attempt_upstream_outcomes(x_upstream, http_status) -> list:
    if not x_upstream or x_upstream.strip(_JS_SPACE) == "-":
        return []
    parts = [s.strip(_JS_SPACE) for s in re.split(r"\s*,\s*|\s+:\s+", x_upstream)]
    addresses = [s for s in parts if s and s != "-"]
    return [{"upstream": u, "ok": i == len(addresses) - 1 and http_status == 200} for i, u in enumerate(addresses)]


def upstream_states(now_ms, upstreams) -> dict:
    def recent(u):
        return u.get("last_ok_ms") is not None and now_ms - u["last_ok_ms"] <= LIMITS["UPSTREAM_STALE_MS"]
    out = {}
    for i, u in enumerate(upstreams):
        stale = not recent(u) and any(j != i and recent(v) for j, v in enumerate(upstreams))
        out[u["upstream"]] = "down" if u.get("last_attempt_ok") is False or stale else "up"
    return out
