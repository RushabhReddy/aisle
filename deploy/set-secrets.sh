#!/usr/bin/env bash
# Copies the keys in .env to AWS, encrypted, and creates a database password the first time.
# Run it from your own computer: deploy/set-secrets.sh
set -euo pipefail
cd "$(dirname "$0")/.."

put() {
  # Through stdin, so the value never shows up in the list of running commands.
  printf '{"Name":"/aisle/%s","Value":"%s","Type":"SecureString","Overwrite":true}' "$1" "$2" |
    aws ssm put-parameter --cli-input-json file:///dev/stdin >/dev/null
  echo "Saved $1"
}

set -a
# shellcheck source=/dev/null
source .env
set +a
for name in GROQ_API_KEY GOOGLE_API_KEY LANGSMITH_API_KEY LANGSMITH_ENDPOINT LANGSMITH_PROJECT; do
  put "$name" "${!name:?is missing from .env}"
done
# The database keeps its first password, so never replace it.
existing=$(aws ssm get-parameters --names /aisle/POSTGRES_PASSWORD --query 'length(Parameters)' --output text)
[[ $existing != 0 ]] || put POSTGRES_PASSWORD "$(openssl rand -hex 24)"
