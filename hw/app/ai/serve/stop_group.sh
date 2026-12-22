#!/usr/bin/env bash
set -euo pipefail
# Usage: ./stop_group.sh 0|1|all
case ${1:-} in 0) ports=(8101 8102 8103 8104);; 1) ports=(8201 8202 8203 8204);; all) ports=(8101 8102 8103 8104 8201 8202 8203 8204);; *) echo 'Usage: stop_group.sh 0|1|all' >&2; exit 2;; esac
run_dir=${ROADCOUNT_RUN_DIR:-/tmp/roadcount-$UID}
for port in "${ports[@]}"; do
    file="$run_dir/$port.pid"; [[ -f $file ]] || continue
    pid=$(cat "$file")
    if [[ $pid =~ ^[0-9]+$ ]] && [[ -r /proc/$pid/cmdline ]] && tr '\0' ' ' < "/proc/$pid/cmdline" | grep -Fq -- "uvicorn serve:app --host 127.0.0.1 --port $port"; then
        kill "$pid"
    fi
    rm -f "$file"
done
