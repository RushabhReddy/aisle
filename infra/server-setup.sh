#!/bin/bash
# Runs once, when the server is created. Terraform fills in the values.
set -euxo pipefail

# The connection drops for a moment when the fixed address is attached
retry() {
  for _ in {1..20}; do "$@" && return; sleep 10; done
  return 1
}

# Extra room for short memory peaks, such as loading the product data
dd if=/dev/zero of=/swapfile bs=1M count=2048
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' >>/etc/fstab

retry dnf install -y docker git

plugins=/usr/local/lib/docker/cli-plugins
mkdir -p $plugins
retry curl -sSfL -o $plugins/docker-compose \
  https://github.com/docker/compose/releases/download/v5.8.1/docker-compose-linux-x86_64
echo "cf2713394ca63900da5d00e0be12045634cea93a504e1ab2f2ae24eed7f2d359  $plugins/docker-compose" | sha256sum -c
chmod +x $plugins/docker-compose
systemctl enable --now docker

mkdir -p /etc/aisle
cat >/etc/aisle/server.env <<'ENV'
AWS_REGION=${region}
REGISTRY=${registry}
SITE_ADDRESS=${domain}
ENV

retry git clone https://github.com/${github_repo}.git /opt/aisle
touch /etc/aisle/ready
