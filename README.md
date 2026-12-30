# MRH-HermeScope

A single-port runtime hub for **ModelScope Studio** / **Hugging Face Spaces** that runs
multiple web apps behind one public port and gives each app its own address.

- 🦉 **Hermes Agent** — gateway + webapp, always updatable (no full redeploy to upgrade)
- 💻 **Code Server** — VS Code in the browser (replaces JupyterLab)
- 🚀 **Cloudflare Worker** — edge path router: one public port → many apps, each with its own sub-domain/address

> **Full plan + progress log: see [PLAN.md](PLAN.md).**

## How it works

One exposed port (7860). The Cloudflare Worker routes:

| Path | Destination | App |
|------|-------------|-----|
| `/hermes/*` | `:9120` | Hermes Webapp |
| `/code/*`   | `:8080` | Code Server |
| `/`         | `:8081` | Monitor (status + links) |

Later (P6) each app can get a dedicated domain, so the Hermes webapp opens on the **origin
that minted its session token** — the root cause of HuggingMes' "Open Hermes from your
terminal" screen.

## Layout

See `PLAN.md` for the repo layout and roadmap (phases P0–P8).

## License

MIT
