#!/usr/bin/env python3
"""
MRH-HermeScope — Cloudflare auto-provision.
Creates/updates a Cloudflare Worker that:
  1. Pings /health on a cron to keep the Studio awake (HuggingMes pattern).
  2. Routes per-app subdomains to /hermes/* and /code/* on the studio host.

Required Studio Secrets (set in ModelScope Studio settings):
  - CLOUDFLARE_WORKERS_TOKEN: Cloudflare API token with Workers permissions.
  - CLOUDFLARE_ACCOUNT_ID (optional): Auto-detected if not set.
  - CLOUDFLARE_KEEPALIVE_ENABLED: Set to 'false' to disable keepalive (default true).
  - CLOUDFLARE_KEEPALIVE_CRON: Cron schedule (default */10 * * * *).

Optional for per-app domains:
  - CLOUDFLARE_HERMES_SUBDOMAIN: e.g. 'hermes-mrh' -> https://hermes-mrh.<subdomain>.workers.dev
  - CLOUDFLARE_CODE_SUBDOMAIN: e.g. 'code-mrh' -> https://code-mrh.<subdomain>.workers.dev
"""
from __future__ import annotations
import json, os, re, sys, time, urllib.request, urllib.error
from pathlib import Path

API_BASE = "https://api.cloudflare.com/client/v4"
STATUS_FILE = Path("/tmp/mrh-cloudflare-status.json")

def cf_request(method: str, path: str, token: str, body: bytes | None = None, ct: str = "application/json"):
    req = urllib.request.Request(
        f"{API_BASE}{path}",
        data=body,
        method=method,
        headers={"Authorization": f"Bearer {token}", "Content-Type": ct},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode())
            msg = (err.get("errors") or [{}])[0].get("message", str(err))
        except:
            msg = f"HTTP {e.code}"
        raise RuntimeError(f"Cloudflare API error: {msg}")
    if not payload.get("success"):
        raise RuntimeError(payload.get("errors", [{}])[0].get("message", "unknown"))
    return payload["result"]

def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", s.lower()).strip("-")[:63] or "mrh"

def get_studio_host() -> str:
    # ModelScope provides these at runtime
    host = os.environ.get("SPACE_HOST", "").strip()
    if host:
        return host
    author = os.environ.get("SPACE_AUTHOR_NAME", "").strip()
    repo = os.environ.get("SPACE_REPO_NAME", "").strip()
    if author and repo:
        return f"{author}-{repo}.modelscope.ai"
    return ""

KEEPALIVE_WORKER_JS = '''addEventListener("fetch", (event) => {{
  event.respondWith(handleRequest(event.request));
}});
addEventListener("scheduled", (event) => {{
  event.waitUntil(ping("cron"));
}});
const TARGET_URL = {target!r};
async function ping(source) {{
  const startedAt = new Date().toISOString();
  try {{
    const response = await fetch(TARGET_URL, {{
      method: "GET",
      headers: {{"user-agent": "MRH-HermeScope-KeepAlive", "cache-control": "no-cache"}},
      cf: {{ cacheTtl: 0, cacheEverything: false }}
    }});
    return {{ ok: response.ok, status: response.status, source, target: TARGET_URL, timestamp: startedAt }};
  }} catch (error) {{
    return {{ ok: false, status: 0, source, target: TARGET_URL, timestamp: startedAt, error: error.message }};
  }}
}}
async function handleRequest(request) {{
  const url = new URL(request.url);
  if (url.pathname === "/" || url.pathname === "/health" || url.pathname === "/ping") {{
    const result = await ping("manual");
    return new Response(JSON.stringify(result, null, 2), {{ status: result.ok ? 200 : 502, headers: {{"content-type": "application/json"}} }});
  }}
  return new Response("MRH KeepAlive", {{ status: 404 }});
}}
'''

def setup_keepalive(token: str, account_id: str, subdomain: str):
    enabled = os.environ.get("CLOUDFLARE_KEEPALIVE_ENABLED", "true").strip().lower()
    if enabled in {"0", "false", "no", "off"}:
        return {"configured": False, "status": "disabled"}
    host = get_studio_host()
    if not host:
        return {"configured": False, "status": "skipped", "message": "no studio host"}
    host = host.removeprefix("https://").removeprefix("http://").split("/")[0]
    target = os.environ.get("CLOUDFLARE_KEEPALIVE_URL", f"https://{host}/health")
    cron = os.environ.get("CLOUDFLARE_KEEPALIVE_CRON", "*/10 * * * *")
    name = slugify(os.environ.get("CLOUDFLARE_KEEPALIVE_WORKER_NAME", f"{host.replace('.','')}-keepalive"))
    code = KEEPALIVE_WORKER_JS.format(target=target)
    cf_request("PUT", f"/accounts/{account_id}/workers/scripts/{name}", token, code.encode(), "application/javascript")
    cf_request("POST", f"/accounts/{account_id}/workers/scripts/{name}/subdomain", token, json.dumps({"enabled": True}).encode())
    cf_request("PUT", f"/accounts/{account_id}/workers/scripts/{name}/schedules", token, json.dumps([{"cron": cron}]).encode())
    url = f"https://{name}.{subdomain}.workers.dev"
    return {"configured": True, "worker": name, "url": url, "target": target, "cron": cron}

ROUTER_WORKER_JS = '''addEventListener("fetch", (event) => {{
  event.respondWith(handleRequest(event.request));
}});
const UPSTREAM = {upstream!r};
const HERMES_PATH = {hermes_path!r};
const CODE_PATH = {code_path!r};
async function handleRequest(request) {{
  const url = new URL(request.url);
  const host = request.headers.get("Host") || "";
  let target = UPSTREAM;
  let prefix = "";
  if (host === {hermes_host!r} || url.pathname.startsWith("/hermes")) {{
    prefix = "/hermes"; target = UPSTREAM + "/hermes";
  }} else if (host === {code_host!r} || url.pathname.startsWith("/code")) {{
    prefix = "/code"; target = UPSTREAM + "/code";
  }}
  const resp = await fetch(target + url.pathname.replace(/^\\/hermes|^\\/code/, ""), {{ headers: {{ ...Object.fromEntries(request.headers), "x-forwarded-prefix": prefix }} }});
  return resp;
}}
'''

def setup_router(token: str, account_id: str, subdomain: str):
    host = get_studio_host()
    if not host:
        return {"configured": False, "status": "skipped", "message": "no studio host"}
    upstream = f"https://{host}"
    hermes_host = os.environ.get("CLOUDFLARE_HERMES_SUBDOMAIN", "")
    code_host = os.environ.get("CLOUDFLARE_CODE_SUBDOMAIN", "")
    if not hermes_host and not code_host:
        return {"configured": False, "status": "skipped", "message": "no subdomains set"}
    code = ROUTER_WORKER_JS.format(
        upstream=upstream,
        hermes_path="/hermes",
        code_path="/code",
        hermes_host=hermes_host,
        code_host=code_host,
    )
    name = slugify(f"mrh-router-{host.replace('.','')}")
    cf_request("PUT", f"/accounts/{account_id}/workers/scripts/{name}", token, code.encode(), "application/javascript")
    cf_request("POST", f"/accounts/{account_id}/workers/scripts/{name}/subdomain", token, json.dumps({"enabled": True}).encode())
    url = f"https://{name}.{subdomain}.workers.dev"
    return {"configured": True, "worker": name, "url": url, "hermes_host": hermes_host, "code_host": code_host}

def main():
    token = os.environ.get("CLOUDFLARE_WORKERS_TOKEN", "").strip()
    if not token:
        print("[MRH] no CLOUDFLARE_WORKERS_TOKEN, skipping auto-provision")
        return 0
    try:
        account_id = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
        if not account_id:
            accounts = cf_request("GET", "/accounts", token)
            if not accounts:
                raise RuntimeError("No Cloudflare account found")
            account_id = accounts[0]["id"]
        subdomain_info = cf_request("GET", f"/accounts/{account_id}/workers/subdomain", token)
        subdomain = (subdomain_info or {}).get("subdomain", "").strip()
        if not subdomain:
            raise RuntimeError("Workers subdomain not enabled")
        result = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "account_id": account_id,
            "subdomain": subdomain,
        }
        result["keepalive"] = setup_keepalive(token, account_id, subdomain)
        result["router"] = setup_router(token, account_id, subdomain)
        STATUS_FILE.write_text(json.dumps(result, indent=2))
        print("[MRH] Cloudflare auto-provision complete")
        return 0
    except Exception as e:
        print(f"[MRH] Cloudflare auto-provision error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
