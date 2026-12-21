#!/usr/bin/env bash
set -euo pipefail
# Usage: MODEL_KIND=baseline|trained AI_API_KEY=... STUDENT_TAG=... ./start_cluster.sh [c1|c2|c3] [all|0|1]
# Restart a stopped group with the same arguments and group 1; stop it with stop_group.sh 1.
here=$(cd "$(dirname "$0")" && pwd)
hw=$(cd "$here/../../.." && pwd)
export HW_RESULTS=${HW_RESULTS:-$hw/results}
mode=${1:-c3}; group=${2:-all}
case "$mode" in c1|c2|c3) ;; *) echo 'mode must be c1, c2 or c3' >&2; exit 2;; esac
case "$group" in all|0|1) ;; *) echo 'group must be all, 0 or 1' >&2; exit 2;; esac
[[ $mode == c3 || $group != 1 ]] || { echo 'c1/c2 use GPU 0 only' >&2; exit 2; }
: "${AI_API_KEY:?Set AI_API_KEY}" "${STUDENT_TAG:?Set STUDENT_TAG}"
export MODEL_KIND=${MODEL_KIND:-trained}
case "$MODEL_KIND" in baseline|trained) ;; *) echo 'invalid MODEL_KIND' >&2; exit 2;; esac
export WEIGHTS=${WEIGHTS:-$HW_RESULTS/train/weights/$([[ $MODEL_KIND == baseline ]] && echo baseline || echo best).pt}
[[ -f $WEIGHTS ]] || { echo "Missing weights: $WEIGHTS" >&2; exit 1; }
export TRAIN_CONFIG=${TRAIN_CONFIG:-$HW_RESULTS/train/train-config.json}
# Pass the same selected validation settings to both model kinds.
eval "$(python3 - <<'PY'
import json, os, shlex
with open(os.environ['TRAIN_CONFIG']) as f: c = json.load(f)
for name, key, default in [('CONF_THRESHOLD','conf_threshold',None), ('IMGSZ','imgsz',640), ('NMS_IOU','nms_iou',0.7)]:
    value = os.environ.get(name, c.get(key, default))
    if value is None: raise SystemExit('Missing ' + key)
    print('export %s=%s' % (name, shlex.quote(str(value))))
PY
)"
export MAX_BATCH=${MAX_BATCH:-32} BATCH_WAIT_MS=${BATCH_WAIT_MS:-5}
[[ $mode != c1 ]] || export MAX_BATCH=1
count=4; [[ $mode == c3 ]] || count=1
count=${WORKERS_PER_GPU:-$count}
[[ $count =~ ^[1-4]$ ]] || { echo 'WORKERS_PER_GPU must be 1..4' >&2; exit 2; }
[[ $mode == c3 || $count == 1 ]] || { echo 'c1/c2 require one worker' >&2; exit 2; }
run_dir=${ROADCOUNT_RUN_DIR:-/tmp/roadcount-$UID}
mkdir -p "$run_dir" "$HW_RESULTS/serving"
chmod 700 "$run_dir"
# Keep key outside committed files and avoid unsafe NGINX string interpolation.
export AUTH_FILE="$run_dir/auth.conf" SERVE_TEMPLATE="$here/nginx/nginx_gpu.conf.tpl" SERVE_MODE="$mode" SERVE_COUNT="$count"
python3 - <<'PY'
import os, pathlib, re
key, tag = os.environ['AI_API_KEY'], os.environ['STUDENT_TAG']
if not re.fullmatch(r'[A-Za-z0-9._~-]+', key): raise SystemExit('AI_API_KEY must use URL-safe token characters')
if not re.fullmatch(r'hw-12a-[a-z0-9]{6}', tag): raise SystemExit('Invalid STUDENT_TAG')
for v in (os.environ['AUTH_FILE'], os.environ['HW_RESULTS']):
    if not re.fullmatch(r'/[A-Za-z0-9_./-]+', v): raise SystemExit('Paths must be absolute and contain only safe characters')
p=pathlib.Path(os.environ['AUTH_FILE']); tmp=p.with_suffix('.tmp')
fd=os.open(tmp, os.O_WRONLY|os.O_CREAT|os.O_TRUNC, 0o600)
with os.fdopen(fd,'w') as f: f.write('map $http_authorization $hw_auth_ok { default 0; "Bearer '+key+'" 1; }\n')
os.replace(tmp,p)
count=int(os.environ['SERVE_COUNT']); mode=os.environ['SERVE_MODE']
ports=[8100+i for i in range(1,count+1)] + ([8200+i for i in range(1,count+1)] if mode == 'c3' else [])
s=pathlib.Path(os.environ['SERVE_TEMPLATE']).read_text().replace('@TAG@',tag).replace('@AUTH_FILE@',str(p)).replace('@RESULTS@',os.environ['HW_RESULTS']).replace('@UPSTREAMS@','\n'.join('        server 127.0.0.1:%d max_fails=1 fail_timeout=10s;' % port for port in ports))
name={'c1':'nginx_c1.conf','c2':'nginx_c2.conf','c3':'nginx.conf'}[mode]
out=pathlib.Path(os.environ['HW_RESULTS'])/'serving'/name; tmp=out.with_suffix('.tmp'); tmp.write_text(s); os.replace(tmp,out)
PY
for gpu in 0 1; do
    [[ $group == all || $group == "$gpu" ]] || continue
    [[ $mode == c3 || $gpu == 0 ]] || continue
    for ((i=1; i<=count; i++)); do
        port=$((8100 + gpu * 100 + i)); pidfile="$run_dir/$port.pid"
        if [[ -f $pidfile ]] && kill -0 "$(cat "$pidfile")" 2>/dev/null; then echo "Worker $port already running; stop it before changing settings" >&2; exit 1; fi
    done
done
for gpu in 0 1; do
    [[ $group == all || $group == "$gpu" ]] || continue
    [[ $mode == c3 || $gpu == 0 ]] || continue
    for ((i=1; i<=count; i++)); do
        port=$((8100 + gpu * 100 + i))
        (cd "$here"; exec env CUDA_VISIBLE_DEVICES="$gpu" PORT="$port" python3 -m uvicorn serve:app --host 127.0.0.1 --port "$port") >>"$run_dir/$port.log" 2>&1 &
        echo "$!" > "$run_dir/$port.pid"
    done
done
printf 'Workers started. Validate and start/reload NGINX with: sudo nginx -t -c %s/serving/%s\n' "$HW_RESULTS" "$([[ $mode == c3 ]] && echo nginx.conf || echo nginx_${mode}.conf)"
