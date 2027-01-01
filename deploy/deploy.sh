#!/usr/bin/env bash
# Runs on the server. Starts one version, and goes back to the last working one if it isn't healthy.
# Usage: deploy.sh <commit>
set -euo pipefail

cd "$(dirname "$0")/.."
config=${AISLE_CONFIG:-/etc/aisle}
# shellcheck source=/dev/null
source "$config/server.env" # AWS_REGION, REGISTRY, SITE_ADDRESS, written when the server is created
export AWS_REGION REGISTRY SITE_ADDRESS
secrets=$config/secrets.env
current=$config/current

compose() {
  docker compose --env-file "$secrets" -f deploy/compose.yml "$@"
}

release() {
  echo "Starting version $1"
  export TAG=$1
  git checkout -q --detach "$1" &&
    compose pull -q &&
    compose up -d --wait --wait-timeout 240 --remove-orphans &&
    compose exec -T caddy caddy reload --config /etc/caddy/Caddyfile
}

load_data_once() {
  compose run --rm -T api python - <<'PY' || compose run --rm -T api python -m api.ingest
import sys
from qdrant_client import QdrantClient
from api.agents.embeddings import REVIEWS_COLLECTION
from api.core.config import config
sys.exit(not QdrantClient(url=config.QDRANT_URL).collection_exists(REVIEWS_COLLECTION))
PY
}

# In a function, because bash reads scripts as it goes and `git checkout` can replace this file.
main() {
  local new=$1 previous=""
  [[ $new =~ ^[0-9a-f]{40}$ ]] || { echo "Not a commit: $new"; exit 2; }
  [[ ! -f $current ]] || previous=$(<"$current")

  (
    umask 077
    aws ssm get-parameters-by-path --path /aisle --with-decryption \
      --query 'Parameters[].[Name,Value]' --output text |
      while read -r name value; do echo "${name##*/}='$value'"; done >"$secrets"
  )
  aws ecr get-login-password | docker login --username AWS --password-stdin "$REGISTRY"

  if release "$new"; then
    echo "$new" >"$current"
    load_data_once
    docker image prune -af --filter until=72h >/dev/null
    echo "Version $new is live"
  else
    compose logs --tail 40 web api || true
    [[ -n $previous ]] || { echo "Failed, and there is no earlier version"; exit 1; }
    echo "Failed, going back to $previous"
    release "$previous"
    exit 1
  fi
  exit
}

main "$@"
