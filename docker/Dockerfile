# MRH-HermeScope — single-port runtime hub
# Phase 0 skeleton: minimal multi-service container (Hermes Webapp + Code Server + Monitor).
# No secrets are baked in; everything comes from Studio Secrets at runtime.

FROM mcr.microsoft.com/devcontainers/base:ubuntu-24.04 AS runtime

# ---------- Hermes Agent (always updatable install) ----------
RUN curl -fsSL https://hermes-agent.nousresearch.com/install.sh -o /tmp/hermes-install.sh \
    && chmod +x /tmp/hermes-install.sh \
    && /tmp/hermes-install.sh --yes || true

# ---------- Code Server (browser VS Code) ----------
RUN curl -fsSL https://code-server.dev/install.sh | sh

# ---------- Node.js (for health-server) ----------
RUN curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y nodejs

# ---------- Supervise (s6-overlay) ----------
RUN apt-get update && apt-get install -y curl jq \
    && curl -fsSL https://github.com/just-containers/s6-overlay/releases/download/v3.1.6.2/s6-overlay-noarch.tar.xz -o /tmp/s6n.tar.xz \
    && tar -C / -Jxpf /tmp/s6n.tar.xz \
    && curl -fsSL https://github.com/just-containers/s6-overlay/releases/download/v3.1.6.2/s6-overlay-x86_64.tar.xz -o /tmp/s6a.tar.xz \
    && tar -C / -Jxpf /tmp/s6a.tar.xz

COPY --chmod=644 s6/ /etc/s6-overlay/s6-rc.d/
COPY entrypoint.sh /app/entrypoint.sh
COPY health-server.js /app/health-server.js
COPY monitor.html /app/monitor.html
WORKDIR /app

# Single exposed port
EXPOSE 7860

ENTRYPOINT ["/init"]
