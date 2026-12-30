#!/bin/bash
# MRH-HermeScope — one-click bootstrap (runs INSIDE the Studio container).
#
# Installs Code Server and (if missing) the Hermes CLI, writes a sane default
# config, then starts the services. No secrets here — they come from env.
set -euo pipefail

echo "[MRH] bootstrap start"

export HERMES_HOME="${HERMES_HOME:-/root/.hermes}"
mkdir -p "$HERMES_HOME" /workspace

# Hermes CLI
if ! command -v hermes >/dev/null 2>&1; then
  curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
fi

# Code Server
if ! command -v code-server >/dev/null 2>&1; then
  curl -fsSL https://code-server.dev/install.sh | sh
fi

# Defaults (all overridable via env)
: "${HERMES_WEBAPP_PORT:=9120}"
: "${CODE_PORT:=8080}"

cat > "$HERMES_HOME/config.env" <<EOF
HERMES_WEBAPP_PORT=$HERMES_WEBAPP_PORT
CODE_PORT=$CODE_PORT
EOF

echo "[MRH] bootstrap done — starting services"
