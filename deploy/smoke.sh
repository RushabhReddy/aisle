#!/usr/bin/env bash
# Checks a running site without using the AI models. Usage: smoke.sh https://example.com
set -euo pipefail

# Tries for about a minute, because a new site can need a moment
expect() {
  local want=$1 got
  shift
  for _ in {1..12}; do
    got=$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 "$@") || true
    [[ $got != "$want" ]] || { echo "ok   ${*: -1} $got"; return; }
    sleep "${SMOKE_WAIT:-5}"
  done
  echo "FAIL ${*: -1}: expected $want, got $got"
  exit 1
}

expect 200 "$1/"
# The API rejects an empty question, which proves the request reached it.
expect 422 -H 'Content-Type: application/json' -d '{"query":"","thread_id":"smoke"}' "$1/api/chat"
