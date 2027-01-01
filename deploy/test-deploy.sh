#!/usr/bin/env bash
# Tests deploy.sh with stand-ins for docker and aws, so nothing real is touched.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export CALLS=$tmp/calls AISLE_CONFIG=$tmp/config BROKEN=none
mkdir "$tmp/bin" "$AISLE_CONFIG"
printf 'AWS_REGION=x\nREGISTRY=registry\nSITE_ADDRESS=example.com\n' >"$AISLE_CONFIG/server.env"

cat >"$tmp/bin/docker" <<'SH'
#!/usr/bin/env bash
echo "${TAG:-} $*" >>"$CALLS"
[[ $1 != login ]] || cat >/dev/null # read the password, as the real one does
[[ $* != *" up "* || $TAG != "$BROKEN" ]]
SH
cat >"$tmp/bin/aws" <<'SH'
#!/usr/bin/env bash
if [[ $1 == ssm ]]; then printf '/aisle/GROQ_API_KEY\tabc\n/aisle/LANGSMITH_PROJECT\tmy project\n'; else echo password; fi
SH
chmod +x "$tmp/bin/"*
export PATH=$tmp/bin:$PATH

# A small repo with three versions of the real script
git init -q "$tmp/repo"
cd "$tmp/repo"
mkdir deploy && cp "$repo/deploy/deploy.sh" deploy/
commit() {
  echo "$1" >version
  git add . && git -c user.name=test -c user.email=test@example.com commit -qm "$1" && git rev-parse HEAD
}
one=$(commit one) two=$(commit two)

check() { if "${@:2}"; then echo "ok   $1"; else echo "FAIL $1"; exit 1; fi; }
fails() { ! "$@" >"$tmp/out" 2>&1; }
live() { [[ $(<"$AISLE_CONFIG/current") == "$1" && $(git rev-parse HEAD) == "$1" ]]; }
last_started() { [[ $(grep " up " "$CALLS" | tail -1) == "$1 "* ]]; }

check "rejects anything that isn't a commit" fails deploy/deploy.sh 'main; reboot'
check "nothing was started" test ! -e "$CALLS"

BROKEN=$one check "a broken first version fails" fails deploy/deploy.sh "$one"
check "and isn't recorded as live" test ! -e "$AISLE_CONFIG/current"

deploy/deploy.sh "$one" >/dev/null
check "first version goes live" live "$one"
check "secrets are only readable by the owner" test "$(stat -c %a "$AISLE_CONFIG/secrets.env")" = 600
check "secrets with spaces survive" grep -qx "LANGSMITH_PROJECT='my project'" "$AISLE_CONFIG/secrets.env"

: >"$CALLS"
BROKEN=$two check "a broken update fails" fails deploy/deploy.sh "$two"
check "the earlier version is started again" last_started "$one"
check "and is still recorded as live" live "$one"
check "old images aren't deleted after a failure" fails grep -q prune "$CALLS"

deploy/deploy.sh "$two" >/dev/null
check "a good update goes live" live "$two"
