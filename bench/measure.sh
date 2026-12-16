#!/bin/bash
set -euo pipefail
server=$1
model=$2
client=$3
"$server" -m "$model" -c 2048 -np 1 -ngl 0 -t 4 -tb 4 --port 8080 >server.log 2>&1 &
pid=$!
trap 'kill "$pid" || true' EXIT
for i in {1..120}; do
    kill -0 "$pid"
    if curl --noproxy '*' -fs 127.0.0.1:8080/health >/dev/null; then break; fi
    sleep .25
done
kill -0 "$pid"
python3 bench/run.py "$client" "$pid" "${@:4}" | python3 -u -c 'import sys,json
for line in sys.stdin:
    print(json.dumps(line.rstrip("\n")))'
