#!/usr/bin/env python3
"""RoadCount serving benchmark. Run `python loadgen.py --help` for usage.

Inputs are supplied at runtime as an ORDERed CSV with columns id,path; paths
are relative to the CSV. Run each configuration after switching NGINX and the
workers to that configuration. No inference data is bundled with this script.
"""
from __future__ import annotations
import argparse
import csv
import datetime as dt
import http.client
import json
import math
import mimetypes
import os
from pathlib import Path
import subprocess
import threading
import time
import urllib.parse
import uuid

LEVELS = (1, 2, 4, 8, 16, 32, 48, 64, 96, 128, 192, 256)
UTC = dt.timezone.utc


def now():
    return dt.datetime.now(UTC).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def timestamp(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


def read_rows(path):
    if not path.exists():
        return []
    with path.open(encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def atomic_json(path, value):
    if path.exists():
        raise FileExistsError(f'{path} exists; choose a new output path')
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp')
    with temp.open('x', encoding='utf-8') as f:
        json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def percentile(values, q):
    return sorted(values)[math.ceil(q * len(values)) - 1] if values else None


def failed(row):
    return row.get('status') != 200 or row.get('error') is not None


def level_summary(rows):
    first = rows[0]
    base = timestamp(first['level_start'])
    selected = [r for r in rows if 10 <= timestamp(r['t_start']) - base < 70]
    good = [r for r in selected if not failed(r) and r.get('t_end')]
    latencies = [(timestamp(r['t_end']) - timestamp(r['t_start'])) * 1000 for r in good]
    p95 = percentile(latencies, .95)
    errors = sum(failed(r) for r in selected)
    rate = 100 * errors / len(selected) if selected else None
    return {'n': first['n'], 'run': first['run'], 'requests': len(selected),
            'error_rate_pct': rate, 'throughput_rps': len(good) / 60,
            'p95_ms': p95, 'pass': rate is not None and rate < 1 and p95 is not None and p95 <= 500}


def summarize(rows):
    result = {'slo': {'p95_ms': 500, 'error_rate_pct': 1}}
    for config in ('c1', 'c2', 'c3'):
        groups = {}
        for r in rows:
            if r['config'] == config:
                groups.setdefault((r['n'], r['run']), []).append(r)
        # Only the first run contributes, including to the list of levels.
        ns = sorted({n for n, _ in groups})
        levels = [level_summary(groups[(n, min(run for nn, run in groups if nn == n))]) for n in ns]
        result[config] = {'capacity': max((x['n'] for x in levels if x['pass']), default=0), 'levels': levels}
    fr = [r for r in rows if r['config'] == 'failover']
    if fr:
        run = min(r['run'] for r in fr)
        fr = [r for r in fr if r['run'] == run]
        base = timestamp(fr[0]['level_start'])
        counts = [0, 0, 0]
        for r in fr:
            start = timestamp(r['t_start']) - base
            end = timestamp(r['t_end']) - base if r.get('t_end') else float('inf')
            if not failed(r) or not 0 <= start < 90:
                continue
            i = 1 if start < 30 <= end else (0 if start < 30 else 1 if start < 40 else 2)
            counts[i] += 1
        result['failover'] = {'n_users': fr[0]['n'], 'errors_0_30': counts[0],
                              'errors_30_40': counts[1], 'errors_40_90': counts[2], 'pass': counts[2] == 0}
    return result


def ordered_items(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        entries = list(csv.DictReader(f))
    if not entries or any(not r.get('id') or not r.get('path') for r in entries):
        raise ValueError('ORDER CSV must contain nonempty id,path columns')
    if len({r['id'] for r in entries}) != len(entries):
        raise ValueError('ORDER CSV contains duplicate ids')
    return [(r['id'], (path.parent / r['path']).resolve()) for r in entries]


def request(url, item, tag, config, n, run, user, level_start, timeout=60):
    ident, path = item
    boundary = 'roadcount' + uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
            f'Content-Type: {mimetypes.guess_type(path.name)[0] or "application/octet-stream"}\r\n\r\n').encode() + path.read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    row = dict(tag=tag, request_id=None, x_upstream=None, status=0, error=None,
               config=config, n=n, run=run, user=user, item_id=ident, level_start=level_start,
               t_start=now(), t_first=None, t_end=None)
    conn = None
    try:
        u = urllib.parse.urlsplit(url)
        conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=timeout)
        headers = {'Content-Type': 'multipart/form-data; boundary=' + boundary}
        if os.environ.get('AI_API_KEY'):
            headers['Authorization'] = 'Bearer ' + os.environ['AI_API_KEY']
        conn.request('POST', u.path or '/predict', body, headers)
        resp = conn.getresponse()
        row.update(status=resp.status, request_id=resp.getheader('X-Request-Id'), x_upstream=resp.getheader('X-Upstream'))
        first = resp.read(1)
        if first:
            row['t_first'] = now()
        resp.read()
        row['t_end'] = now()
        if resp.status != 200:
            row['error'] = f'HTTP {resp.status}'
    except (OSError, http.client.HTTPException) as exc:
        row['error'] = type(exc).__name__
    finally:
        if conn:
            conn.close()
    return row


def run_level(args, items, n, run, duration, stop_callback=None):
    start = now()
    begin = time.monotonic()
    deadline = begin + duration
    lock = threading.Lock()
    rows = []
    def worker(user):
        j = 0
        while time.monotonic() < deadline:
            item = items[(user + j) % len(items)]
            j += 1
            row = request(args.url, item, args.tag, args.config, n, run, user, start)
            with lock:
                rows.append(row)
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(n)]
    for thread in threads:
        thread.start()
    stop_time = None
    stop_error = None
    if stop_callback:
        time.sleep(max(0, begin + 30 - time.monotonic()))
        stop_time = now()
        try:
            stop_callback()
        except Exception as exc:
            stop_error = exc
    for thread in threads:
        thread.join()
    return rows, start, stop_time, stop_error


def append_level(path, rows):
    # Preserve all earlier completed levels; replace atomically after each level.
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp')
    with temp.open('x', encoding='utf-8') as out:
        if path.exists():
            with path.open(encoding='utf-8') as old:
                for line in old:
                    out.write(line)
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + '\n')
        out.flush()
        os.fsync(out.fileno())
    os.replace(temp, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    for command in ('run', 'failover'):
        p = sub.add_parser(command)
        p.add_argument('--order', type=Path, required=True, help='CSV in ORDER with id,path columns')
        p.add_argument('--tag', required=True)
        p.add_argument('--url', default='http://127.0.0.1:8080/predict')
        p.add_argument('--raw', type=Path, required=True)
        if command == 'run':
            p.add_argument('--config', choices=('c1', 'c2', 'c3'), required=True)
        else:
            p.add_argument('--summary', type=Path, required=True)
            p.add_argument('--timeline', type=Path, required=True)
            p.add_argument('--stop-command', nargs='+', required=True, help='command to stop all GPU 1 worker processes')
            p.add_argument('--upstream', action='append', required=True, help='stopped GPU 1 upstream; repeat for each')
    p = sub.add_parser('summarize')
    p.add_argument('--raw', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.command == 'summarize':
        atomic_json(args.output, summarize(read_rows(args.raw)))
        return
    u = urllib.parse.urlsplit(args.url)
    if u.scheme != 'http' or u.hostname != '127.0.0.1' or u.port != 8080:
        parser.error('URL must use NGINX at http://127.0.0.1:8080')
    items = ordered_items(args.order)
    for _, path in items:
        if not path.is_file():
            raise FileNotFoundError(path)
    old = read_rows(args.raw)
    if args.command == 'run':
        failures = 0
        for n in LEVELS:
            runs = [r['run'] for r in old if r['config'] == args.config and r['n'] == n]
            if runs:
                first = min(runs)
                result = level_summary([r for r in old if r['config'] == args.config and r['n'] == n and r['run'] == first])
            else:
                rows, _, _, _ = run_level(args, items, n, 1, 70)
                append_level(args.raw, rows)
                old.extend(rows)
                result = level_summary(rows)
            print(json.dumps(result), flush=True)
            failures = failures + 1 if not result['pass'] else 0
            if failures == 2:
                break
    else:
        args.config = 'failover'
        if args.timeline.exists() or any(r['config'] == 'failover' for r in old):
            raise FileExistsError('failover already exists; preserve previous evidence')
        if any(not __import__('re').fullmatch(r'127\.0\.0\.1:820[1-4]', x) for x in args.upstream):
            parser.error('GPU 1 upstreams must be 127.0.0.1:8201 through 8204')
        summary = json.loads(args.summary.read_text(encoding='utf-8'))
        capacity = summarize(old)['c3']['capacity']
        if summary['c3']['capacity'] != capacity or not summary['c3']['levels']:
            raise ValueError('summary does not match raw c3 capacity')
        n = max(1, capacity // 2)
        rows, start, stop, error = run_level(args, items, n, 1, 90, lambda: subprocess.run(args.stop_command, check=True))
        append_level(args.raw, rows)
        atomic_json(args.timeline, {'tag': args.tag, 't0_utc': start, 'stop_utc': stop,
                                    'restart_utc': None, 'stopped_upstreams': args.upstream, 'n_users': n})
        if error:
            raise RuntimeError('stop command failed; failover evidence is invalid') from error


if __name__ == '__main__':
    main()
