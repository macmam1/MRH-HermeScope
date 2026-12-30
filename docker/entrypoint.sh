#!/bin/bash
# MRH-HermeScope entrypoint — runs bootstrap + auto-provision, then s6-overlay.
set -e

echo "[MRH] entrypoint start"

export HERMES_HOME="${HERMES_HOME:-/root/.hermes}"
mkdir -p "$HERMES_HOME" /workspace /mnt/workspace

# Bootstrap missing deps
if [ -x /app/bootstrap.sh ]; then
  bash /app/bootstrap.sh || true
fi

# Cloudflare auto-provision (keepalive + per-app addresses) — best effort
if [ -n "${CLOUDFLARE_WORKERS_TOKEN:-}" ]; then
  python3 /app/scripts/cloudflare-auto-provision.py 2>/dev/null || echo "[MRH] auto-provision skipped"
fi

echo "[MRH] starting s6-overlay"
exec /init
