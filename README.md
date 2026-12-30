---
title: MRH-HermeScope
emoji: 🦉
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# MRH-HermeScope

A single-port runtime hub for **ModelScope Studio** / **Hugging Face Spaces** that runs
multiple web apps behind one public port and gives each app its own address.

## What it runs
- 🦉 **Hermes Agent** — gateway + webapp (always updatable without full redeploy)
- 💻 **Code Server** — VS Code in the browser (replaces JupyterLab)
- 🚀 **Cloudflare Worker** — edge path router: one public port → many apps

## How it works
One exposed port (7860). The Cloudflare Worker routes:
| Path | Destination | App |
|------|-------------|-----|
| `/hermes/*` | `:9120` | Hermes Webapp |
| `/code/*` | `:8080` | Code Server |
| `/` | `:8081` | Monitor |

Later (P6) each app can get a dedicated domain, so the Hermes webapp opens on the **origin
that minted its session token** — the root cause of HuggingMes' "Open Hermes from your
terminal" screen.

## Studio constraints handled
- Only port **7860** is exposed publicly; all internal services bind to loopback.
- Multi-port is solved by an in-container reverse proxy (health-server.js).
- Persistent data goes to **/mnt/workspace** (ModelScope persistent volume).
- Secrets come from Studio Secrets / runtime env — never committed.
- Docker SDK selected at Studio creation (required for custom Dockerfiles).

## Links
- GitHub: https://github.com/macmam1/MRH-HermeScope
- Plan & progress: PLAN.md
- Architecture: docs/ARCHITECTURE.md
- ModelScope limits: docs/MODELSCOPE_LIMITS.md

## License
MIT
