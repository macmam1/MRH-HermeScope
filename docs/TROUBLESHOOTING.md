# MRH-HermeScope — Troubleshooting

## "Open Hermes from your terminal" (the HuggingMes bug)

Cause: Hermes is a per-origin SPA. The launch ticket is stored in
`sessionStorage` under a key built from `window.location.origin` and the base path, so a
proxy that forwards `/hermes/` on the same origin works only if the SPA is served with a
matching base path and the ticket is minted on that same origin.

Fix (planned in P2): give the Hermes webapp a dedicated origin (sub-domain or a separate
Worker host) so the ticket is minted and consumed on the same origin, and serve it to / on
that origin. In this repo that's the `HERMES_APP_HOST` branch of the Worker.

## Health page says everything down

Run inside the container:
    curl -s localhost:7860/health
If it returns `{ "ok": true }`, the proxy is up; use the per-app check below.

## Port already in use (7860)

Only one process may bind 7860. Ensure the previous health-server was stopped:
    curl -s localhost:7860/health

## Code Server won't load

Code Server binds 127.0.0.1:8080; confirm it is under supervision:
    ps aux | grep -i code-server

## Gateway keeps restarting

Check the Hermes config for the API key format (must be 16+ chars). See also the logs
under the Studio filesystem; do not paste keys into any ticket.
