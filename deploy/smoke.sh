#!/usr/bin/env bash
# Checks a running site without using the AI models. Usage: smoke.sh https://example.com
set -euo pipefail

expect() {
  local want=$1 got
  shift
  got=$(curl -s -o /dev/null -w '%{http_code}' --retry 12 --retry-delay 5 --retry-all-errors --max-time 15 "$@") || true
  [[ $got == "$want" ]] || { echo "FAIL ${*: -1}: expected $want, got $got"; exit 1; }
  echo "ok   ${*: -1} $got"
}

expect 200 "$1/"
# The API rejects an empty question, which proves the request reached it.
expect 422 -H 'Content-Type: application/json' -d '{"query":"","thread_id":"smoke"}' "$1/api/chat"
