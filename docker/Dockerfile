# MRH-HermeScope — single-port runtime hub
# Phase 1: Hermes Gateway + Webapp + Code Server with s6 supervision
# No secrets are baked in; everything comes from Studio Secrets at runtime.

FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04 AS runtime

# ---------- System deps ----------
RUN apt-get update && apt-get install -y curl jq git git-lfs && rm -rf /var/lib/apt/lists/*

# ---------- Node.js 20 (for health-server) ----------
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y nodejs

# ---------- Code Server (VS Code in browser) ----------
RUN curl -fsSL https://code-server.dev/install.sh | sh

# ---------- Hermes Agent (CLI only; runs via s6) ----------
RUN curl -fsSL https://hermes-agent.nousresearch.com/install.sh -o /tmp/hermes-install.sh \
    && chmod +x /tmp/hermes-install.sh \
    && /tmp/hermes-install.sh --yes || true

# ---------- s6-overlay (process supervisor) ----------
RUN curl -fsSL https://github.com/just-containers/s6-overlay/releases/download/v3.2.0.0/s6-overlay-noarch.tar.xz -o /tmp/s6n.tar.xz \
    && tar -C / -Jxpf /tmp/s6n.tar.xz \
    && curl -fsSL https://github.com/just-containers/s6-overlay/releases/download/v3.2.0.0/s6-overlay-x86_64.tar.xz -o /tmp/s6a.tar.xz \
    && tar -C / -Jxpf /tmp/s6a.tar.xz

# ---------- App files ----------
COPY s6/ /etc/s6-overlay/s6-rc.d/
COPY entrypoint.sh /app/entrypoint.sh
COPY health-server.js /app/health-server.js
COPY monitor.html /app/monitor.html

# Persistent volume (ModelScope)
VOLUME ["/mnt/workspace"]

WORKDIR /app
EXPOSE 7860

ENTRYPOINT ["/init"]
