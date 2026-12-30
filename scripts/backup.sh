#!/bin/bash
# MRH-HermeScope — backup before deploy (ModelScope wipe protection)
set -euo pipefail

BACKUP_ROOT="/mnt/workspace/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="$BACKUP_ROOT/$DATE"

mkdir -p "$BACKUP_DIR"

# Backup Hermes home and config
cp -r "$HOME/.hermes" "$BACKUP_DIR/hermes_home" 2>/dev/null || true
cp -r /opt/hermes "$BACKUP_DIR/hermes_opt" 2>/dev/null || true
cp /opt/data/config.yaml "$BACKUP_DIR/hermes_config.yaml" 2>/dev/null || true

# Backup workspace (user code)
cp -r /workspace "$BACKUP_DIR/workspace" 2>/dev/null || true

echo "[MRH] Backup saved to $BACKUP_DIR"
ls -la "$BACKUP_DIR"
