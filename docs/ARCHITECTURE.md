# MRH-HermeScope — Architecture

## One exposed port, many apps

```
internet
   │
   ▼  Cloudflare Worker (edge, optional custom domains)
   │      /hermes/*  →  Studio :7860  →  127.0.0.1:9120  (Hermes Webapp)
   │      /code/*    →  Studio :7860  →  127.0.0.1:8080  (Code Server)
   │      /          →  Studio :7860  →  minimal monitor page
   ▼
ModelScope Studio container   ← only port 7860 is reachable
        └── s6 supervises: hermes-webapp, code-server, health-server
```

## Parts

1. `docker/entrypoint.sh` — fixed entrypoint, starts the supervisor.
2. `docker/health-server.js` — tiny reverse proxy on 7860 (no new port).
3. `docker/s6/*` — s6-overlay service definitions (updatable independently).
4. `cloudflare/worker/*` — edge router; can be skipped and replaced by direct
   sub-paths when a Worker is not desired (P0 works either way).
5. `scripts/*` — bootstrap + in-place Hermes updates.

## Lifecycle

- **First boot**: `docker/entrypoint.sh` → `bootstrap.sh` (installs Code Server and
  Hermes if missing) → s6 brings up services.
- **Upgrade Hermes**: `scripts/update-hermes.sh` → Hermes swapped, webapp restarted,
  gateway untouched.
- **Redeploy**: only the container restarts; config and sessions persist on disk.
