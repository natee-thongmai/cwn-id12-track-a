#!/usr/bin/env python3
"""Offline evidence checks; INCOMPLETE means further verification is required.

Usage: python selfcheck.py --repo /path/to/repo --live /path/to/evidence/live
Never reads the hidden evaluation dataset. Does not replace hw_checker.
"""
import argparse
import collections
import csv
import gzip
import hashlib
import json
import re
from pathlib import Path
from loadgen import read_rows, summarize, timestamp


def readtext(path):
    if path.exists():
        return path.read_text(encoding='utf-8')
    gz = Path(str(path) + '.gz')
    if gz.exists():
        with gzip.open(gz, 'rt', encoding='utf-8') as f:
            return f.read()
    raise FileNotFoundError(path)


def rows(path):
    return [json.loads(x) for x in readtext(path).splitlines() if x.strip()]


def compare(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and all(k in b and compare(v, b[k]) for k, v in a.items())
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(compare(x, y) for x, y in zip(a, b))
    if isinstance(a, bool) or a is None:
        return a == b
    if isinstance(a, (float, int)):
        return isinstance(b, (float, int)) and abs(a-b) <= abs(a)*.01 + 1e-9
    return a == b


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[4])
    p.add_argument('--live', type=Path, help='checkout of evidence/live')
    args = p.parse_args(); root = args.repo; hw = root/'hw'; serving = hw/'results/serving'; quality = hw/'results/quality'
    results = {}
    def check(name, fn):
        try:
            ok, detail = fn()
            results[name] = {'status': 'PASS' if ok else 'FAIL', 'detail': detail}
        except (OSError, ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as e:
            results[name] = {'status': 'INCOMPLETE', 'detail': str(e)}
    def access():
        entries = [line.split('|') for line in readtext(serving/'nginx_access.log').splitlines() if line.strip()]
        if any(len(x) != 9 for x in entries): raise ValueError('invalid NGINX log format')
        return entries
    def k7():
        log = access(); index = collections.defaultdict(list)
        for x in log: index[x[0]].append(x)
        req = rows(quality/'predictions.jsonl') + rows(quality/'baseline_predictions.jsonl') + rows(serving/'loadgen_raw.jsonl')
        ids = [r.get('request_id') for r in req if r.get('request_id')]
        bad = len(ids) != len(set(ids))
        for r in req:
            rid = r.get('request_id')
            if not rid: continue
            a = index[rid]
            end = r.get('t_end') or r.get('t_recv')
            bad |= len(a) != 1 or not end or (len(a) == 1 and (r.get('x_upstream') != a[0][2] or abs(timestamp(end)-float(a[0][1])) > 2))
        return not bad, 'request IDs, upstreams, and timestamps'
    def k8():
        log = access()
        for x in log:
            if not all(re.fullmatch(r'127\.0\.0\.1:(?:810[1-4]|820[1-4])', a.strip()) for a in x[2].split(',')): return False, 'invalid upstream'
        for data in (rows(quality/'predictions.jsonl') + rows(quality/'baseline_predictions.jsonl'), [r for r in rows(serving/'loadgen_raw.jsonl') if r['config']=='c3']):
            groups = [0, 0]
            for r in data:
                upstream = r.get('x_upstream') or ''
                for i, prefix in enumerate(('127.0.0.1:81','127.0.0.1:82')):
                    if prefix in upstream: groups[i] += 1
            if not data or min(groups)/len(data) < .2: return False, 'GPU group distribution below 20%'
        return True, 'loopback upstreams and group distribution'
    def k9():
        manifest = list(csv.DictReader(readtext(quality/'manifest.csv').splitlines()))
        ids = [r['id'] for r in manifest]
        if not ids or len(set(ids)) != len(ids): return False, 'empty or duplicate manifest'
        for name in ('predictions.jsonl','baseline_predictions.jsonl'):
            data = rows(quality/name)
            if len(data) != len(ids) or {r['id'] for r in data} != set(ids): return False, 'prediction coverage'
            for r in data:
                for key in ('tag','id','model','request_id','x_upstream','t_send','t_recv','status','raw','answer','error'):
                    if key not in r: return False, 'missing prediction field '+key
                if r['status'] == 200 and r['error'] is None:
                    raw = r['raw']; answer = {k: 0 for k in ('car','bus','truck')}
                    for b in raw['boxes']:
                        if b['conf'] >= raw['conf_threshold']: answer[b['cls']] += 1
                    if answer != r['answer']: return False, 'raw and answer differ'
        raise ValueError('coverage and answer checked; confidence variability and secret-label scores require hw_checker')
    def k10():
        raw = rows(serving/'loadgen_raw.jsonl'); reported = json.loads(readtext(serving/'summary.json'))
        expected = summarize(raw)
        if not raw or not all(expected[c]['levels'] for c in ('c1','c2','c3')) or 'failover' not in expected: return False, 'missing configuration or failover'
        exact = all(expected[c]['capacity'] == reported[c]['capacity'] for c in ('c1','c2','c3'))
        exact = exact and all(expected['failover'][k] == reported['failover'][k] for k in ('n_users','errors_0_30','errors_30_40','errors_40_90'))
        return exact and compare(expected, reported), 'summary recalculated from raw'
    def k11():
        timeline = json.loads(readtext(serving/'failover_timeline.json')); stop = timestamp(timeline['stop_utc'])
        if abs(stop-timestamp(timeline['t0_utc'])-30)>2: return False, 'stop outside 30 ± 2 seconds'
        if timeline.get('restart_utc') and timestamp(timeline['restart_utc'])-timestamp(timeline['t0_utc']) < 90: return False, 'restart before 90 seconds'
        readtext(serving/'nginx_error.log')
        if args.live: readtext(args.live/'heartbeat.jsonl')
        raise ValueError('timeline checked; correlate NGINX error and GPU memory heartbeat manually')
    def k12():
        readtext(hw/'results/cost.md')
        if not args.live: raise ValueError('provide --live for billing and teardown evidence')
        readtext(args.live/'vast_billing.csv'); readtext(args.live/'instances_empty.txt'); readtext(args.live/'heartbeat.jsonl')
        raise ValueError('billing and teardown evidence present; verify totals and final timestamps manually')
    def k15():
        if not args.live: raise ValueError('provide --live for timelapse and heartbeat')
        hb = readtext(args.live/'heartbeat.jsonl'); frames = sorted((args.live/'timelapse/frames').glob('*.jpg'))
        if not frames: raise ValueError('no timelapse frames')
        for frame in frames:
            if hashlib.sha256(frame.read_bytes()).hexdigest() not in hb: return False, 'frame hash absent from heartbeat: '+frame.name
        raise ValueError('frame hashes checked; verify timing, phase and visual loss/util manually')
    def structure():
        paths = ['README.md','submission.json','hw/PROMPTS.md','hw/DELIVERY.md','hw/docs','hw/plan','hw/agent-team','hw/app','hw/results','hw/evidence','hw/test']
        missing = [x for x in paths if not (root/x).exists()]
        return not missing, 'missing: '+', '.join(missing) if missing else 'top-level required paths present'
    def sizes():
        violations=[]
        evidence = hw/'evidence'; files = list(evidence.rglob('*')) if evidence.exists() else []
        livefiles = list(args.live.rglob('*')) if args.live and args.live.exists() else []
        files = [x for x in files+livefiles if x.is_file()]
        for f in files:
            size=f.stat().st_size
            limit = 150000 if f.suffix.lower() in ('.jpg','.jpeg') and 'frames' in f.parts else 3000000 if f.suffix.lower()=='.gif' else 10000000 if f.suffix.lower()=='.mp4' else 25000000
            if size > limit: violations.append(str(f))
        for pat in ('loadgen_raw.jsonl','nginx_access.log','nginx_error.log'):
            f=serving/pat
            if f.exists() and f.stat().st_size>50000000: violations.append(str(f)+' requires gzip')
        if sum(f.stat().st_size for f in files)>200000000: violations.append('combined evidence > 200 MB')
        if not args.live: raise ValueError('provide --live to check both branches')
        return not violations, ', '.join(violations) or 'file ceilings checked'
    for name, fn in [('K7',k7),('K8',k8),('K9',k9),('K10',k10),('K11',k11),('K12',k12),('K15',k15),('structure',structure),('sizes',sizes)]: check(name, fn)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if all(x['status']=='PASS' for x in results.values()) else 1

if __name__ == '__main__':
    raise SystemExit(main())
