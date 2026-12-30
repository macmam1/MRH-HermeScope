#!/bin/bash
# MRH-HermeScope entrypoint — the only process ModelScope runs.
# It supervises the internal services. The health-server listens on 7860.
set -e

echo "[MRH] entrypoint start"

# Hermes config home
export HERMES_HOME="${HERMES_HOME:-/root/.hermes}"
mkdir -p "$HERMES_HOME"

# Start health-server (port 7860) in the foreground; it proxies /hermes and /code.
echo "[MRH] starting health-server on 7860"
exec node /app/health-server.js
