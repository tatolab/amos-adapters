#!/usr/bin/env bash
# Amos exec adapter — runs a command and returns stdout as body.
#
# Usage:
#   @exec:ls -la /tmp
#   @exec:kubectl logs deploy/api --tail=20
#   @exec:psql -c '\d users' mydb
#
# The entire reference string after "exec:" is the command to run.

set -euo pipefail

case "${1:-}" in
  resolve)
    shift
    cmd="$*"
    output=$(eval "$cmd" 2>&1) || true
    # Escape for JSON
    escaped=$(printf '%s' "$output" | python3 -c 'import sys,json; print(json.dumps(sys.stdin.read()))')
    echo "{\"body\": $escaped}"
    ;;
  batch)
    shift
    # Parse JSON array, resolve each
    echo "$1" | python3 -c '
import sys, json, subprocess
refs = json.loads(sys.stdin.read())
results = {}
for ref in refs:
    try:
        out = subprocess.run(ref, shell=True, capture_output=True, text=True)
        results[ref] = {"body": out.stdout + out.stderr}
    except Exception as e:
        results[ref] = {"body": f"Error: {e}"}
print(json.dumps(results))
'
    ;;
  *)
    echo "Usage: $0 <resolve|batch> <command>" >&2
    exit 1
    ;;
esac
