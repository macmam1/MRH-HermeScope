# MRH-HermeScope — Master Plan

> **Owner:** MRH (macmam1) · **Repo:** https://github.com/macmam1/MRH-HermeScope · **License:** MIT
> **Purpose of this file:** single source of truth for the project plan AND the progress log.
> **Rule:** every session/agent that changes the repo MUST update the *Progress Log* and the *Roadmap* below.
> Never store secrets, tokens, keys or personal data in this repository.

---

## 1. Goal

A single-port runtime hub for **ModelScope Studio** (and Hugging Face Spaces, same one-port
constraint) that runs multiple web apps behind **one public port (7860)** and gives each app
its own public address.

Target apps:

| App | What it is | Internal port |
|-----|-----------|---------------|
| Hermes Gateway | Hermes Agent gateway (messaging + cron) | 9119 |
| Hermes Webapp | Hermes Agent web UI (`hermes webapp`, replaces the deprecated `hermes dashboard`) | 9120 |
| Code Server | VS Code in the browser (replaces JupyterLab) | 8080 |
| Monitor | Simple status page (links to the other apps) | 8081 |

### Why this project exists

HuggingMes (https://github.com/somratpro/HuggingMes) solves the same one-port problem for
Hugging Face Spaces with a Node health-server that proxies `/app/` to the Hermes dashboard.
It has known limits:

1. The Hermes dashboard shows **"Open Hermes from your terminal"** when served under a
   sub-path — the SPA is per-origin (`sessionStorage` keyed by `window.location.origin`)
   and the one-use launch ticket is bound to the origin.
2. No per-app public address — everything is one host + sub-paths.
3. Hermes is embedded into `start.sh`, so updating Hermes requires a full redeploy.
4. Only JupyterLab as the terminal.

**MRH-HermeScope is the clean redesign: Hermes always updatable + Code Server + a path
router at the edge (Cloudflare Worker) so every app gets its own address.**

---

## 2. Architecture

```
                        ┌──────────────────────────────┐
                        │  Cloudflare Worker (edge)    │
                        │  path router + auth          │
                        │  /hermes → :9120             │
                        │  /code   → :8080             │
                        │  /       → :8081             │
                        └──────────────┬───────────────┘
                                       │  one public port
                        ┌──────────────▼───────────────┐
                        │  ModelScope Studio container  │
                        │  port 7860 (only exposed)     │
                        │  ┌────────┐ ┌────────┐ …      │
                        │  │9120    │ │8080    │        │
                        │  │hermes  │ │code    │        │
                        │  └────────┘ └────────┘        │
                        └───────────────────────────────┘
```

### Key design decisions

1. **One exposed port (7860).** Everything else binds loopback (`127.0.0.1`).
2. **Cloudflare Worker at the edge** does path routing, prefix stripping and token auth.
   The container needs no Node proxy layer for routing (only a tiny `/health` server).
3. **Hermes Gateway and Hermes Webapp are separate s6 services**, not baked into
   `start.sh`, so they can be upgraded without redeploying the whole studio.
4. **Code Server replaces JupyterLab** (VS Code: LSP, terminal, extensions).
5. **Every app gets its own address** (sub-path now, custom domain later).
6. **No secrets in the repo** — all via ModelScope Studio Secrets / env.

### The sub-path problem (to be solved in Phase 2)

Root cause found on the previous deployment (HuggingMes) — documented, not guessed:

- `web/src/main.tsx` (Hermes) computes
  `signedIn = !!window.__HERMES_AUTH_REQUIRED__ || adoptLaunchSession(HERMES_BASE_PATH)`.
- `web/src/lib/launch-session.ts` stores the session token in `sessionStorage` with a key
  built from `window.location.origin` + `basePath` → the ticket only works on the exact
  origin that minted it.
- The `/app/` proxy did not forward `X-Forwarded-Prefix`, so
  `__HERMES_BASE_PATH__` was empty → absolute asset URLs → SPA breaks under a sub-path →
  the "Open Hermes from your terminal" fallback screen is rendered.

Fix plan (Phase 2): serve Hermes Webapp through the Worker on its **own** hostname
(e.g. `hermes.<domain>`) OR forward `X-Forwarded-Prefix` + issue the launch ticket on the
same origin. A dedicated origin keeps `sessionStorage` valid.

---

## 3. Repository layout

```
.github/workflows/     CI, build, release
cloudflare/            Worker path router (edge) + deploy script
docker/                Dockerfile, entrypoint, s6 service definitions
config/                config templates (no secrets)
scripts/               setup, update-hermes, backup, health-check
docs/                  architecture, deployment, troubleshooting
tests/                 unit + integration
PLAN.md                this file (plan + progress log)
```

---

## 4. Roadmap (phases)

| Phase | Deliverable | Status |
|-------|-------------|--------|
| **P0** | Repo scaffold, PLAN.md, README, CI, Dockerfile skeleton | ✅ done |
| **P1** | Hermes Gateway + Webapp as updatable s6 services | ⬜ |
| **P2** | Fix the sub-path / per-origin problem so the Webapp opens | ⬜ |
| **P3** | Code Server service | ⬜ |
| **P4** | Cloudflare Worker path router deployed | ⬜ |
| **P5** | ModelScope Studio deploy (one port) | ⬜ |
| **P6** | Custom domain per app (DNS + TLS) | ⬜ |
| **P7** | CI/CD: build → push image → deploy on tag | ⬜ |
| **P8** | Backup + `update-hermes.sh` (no full redeploy) | ⬜ |

---

## 5. Progress Log

> Append new entries at the top. Format: `date — what changed — evidence/test result`.

- **2026-12-30 (v0.1.0-dev)** — P1 in progress: added Hermes Gateway s6 service, rewrote health-server.js (pure Node, no npm deps), added cloudflare-auto-provision.py (keepalive + per-app subdomains), added secrets.env.example. Borrowed HuggingMes keepalive pattern. Next: commit, tag v0.1.0, test deploy to maximam/HERMES.
- **2026-12-30 (v0.0.1)** — P0 scaffold complete: VERSION file, backup/health-check scripts, release workflow, MODELSCOPE_LIMITS.md. Read official ModelScope docs (`/docs/studios/docker.md`, `/docs/studios/intro.md`, `/docs/studios/resource-selections.md`) and extracted hard limits (port 7860, persistent `/mnt/workspace`, runtime env injection, multi-port via reverse proxy). Committed as v0.0.1.
- **2026-12-30** — Repo `macmam1/MRH-HermeScope` created (public). PLAN.md added.
  Next: P0 scaffold (Dockerfile, s6, Worker skeleton).

---

## 6. Constraints (never forget)

- ModelScope Studio: **only port 7860** is exposed publicly. No other port works.
- Full redeploy **deletes everything** — always back up first.
- No secrets in git (tokens live in ModelScope Secrets / environment).
- All Helm/Hermes release checks must use official sources only — no guesswork.
- Git commits/actions are approval-gated by the user (MH).
- Verify with real command output before claiming success.
- **First deployment target**: `maximam/HERMES` Studio (replace existing HuggingMes-like setup).
