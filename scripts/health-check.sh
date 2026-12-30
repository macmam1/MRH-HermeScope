#!/bin/bash
# MRH-HermeScope — health check for all services
set -euo pipefail

HERMES_PORT="${HERMES_WEBAPP_PORT:-9120}"
CODE_PORT="${CODE_PORT:-8080}"
PUBLIC_PORT="7860"

echo "[MRH] Health check"

# Check health-server (public port)
echo -n "Public ingress (7860): "
curl -sf "http://127.0.0.1:$PUBLIC_PORT/health" | jq . 2>/dev/null || echo "FAIL"

# Check Hermes webapp (internal)
echo -n "Hermes Webapp ($HERMES_PORT): "
curl -sf "http://127.0.0.1:$HERMES_PORT/health" | jq . 2>/dev/null || echo "FAIL"

# Check Code Server (internal)
echo -n "Code Server ($CODE_PORT): "
curl -sf "http://127.0.0.1:$CODE_PORT/health" | jq . 2>/dev/null || echo "OK (no JSON)" || echo "FAIL"

echo "[MRH] Done"
