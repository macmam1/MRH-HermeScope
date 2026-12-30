#!/bin/bash
# MRH-HermeScope — in-place Hermes update (no full redeploy).
#
# Pulls the latest Hermes CLI inside the running Studio container and restarts
# only the Hermes service. Meant to be run from the container terminal.
set -euo pipefail

echo "[MRH] checking current Hermes version"
hermes --version 2>/dev/null || echo "(version unknown)"

echo "[MRH] fetching latest Hermes"
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash

echo "[MRH] restarting Hermes webapp service"
# s6 restart of the single service; the gateway stays up (no cutover)
s6-svc -h /run/service/hermes-webapp 2>/dev/null || true

echo "[MRH] update complete"
