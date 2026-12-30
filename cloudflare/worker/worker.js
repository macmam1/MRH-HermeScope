// MRH-HermeScope Worker — edge path router
//
// This Worker gives every app its own public address while only one port (7860)
// is exposed by ModelScope Studio. It strips the reserved path prefix and
// forwards the request to the running service inside the container.
//
// Routes (examples):
//   https://hermes.example.com/  -> http://<studio>.modelscope.ai:7860/hermes/
//   https://code.example.com/    -> http://<studio>.modelscope.ai:7860/code/
//   https://<studio>.example.com /        -> monitor page

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    // OPTIONS for CORS preflight on the monitor page
    if (request.method === 'OPTIONS') {
      return new Response(null, { headers: {
        'access-control-allow-origin': '*',
        'access-control-allow-methods': 'GET,POST,OPTIONS',
        'access-control-allow-headers': 'content-type'
      }});
    }

    // Is the frontend domain or the studio host?
    const host = request.headers.get('Host') || '';
    const studio = env.STUDIO_UPSTREAM; // e.g. https://maximam-HermeScope-Studio-by-a-prod...modelscope.ai
    const upstream = (path) => new URL(path, studio).toString();

    // Path-prefix routing (no dedicated hostnames yet)
    if (env.HERMES_APP_HOST && host === env.HERMES_APP_HOST) {
      return proxyTo(upstream('/hermes/'), request);
    }
    if (env.CODE_APP_HOST && host === env.CODE_APP_HOST) {
      return proxyTo(upstream('/code/'), request);
    }

    // `/hermes/*` and `/code/*` on the same host
    if (url.pathname.startsWith('/hermes')) {
      return proxyTo(upstream('/hermes' + url.pathname.slice('/hermes'.length)), request);
    }
    if (url.pathname.startsWith('/code')) {
      return proxyTo(upstream('/code' + url.pathname.slice('/code'.length)), request);
    }

    // Everything else -> monitor page on container
    if (url.pathname === '/' || url.pathname === '/index.html') {
      return proxyTo(upstream('/'), request);
    }
    return new Response('MRH-HermeScope — nothing here', { status: 404 });
  },
};

async function proxyTo(target, request) {
  const res = await fetch(target, request);
  // Preserve status; add CORS (simple, GET only)
  const headers = new Headers(res.headers);
  headers.set('access-control-allow-origin', '*');
  return new Response(res.body, {
    status: res.status,
    statusText: res.statusText,
    headers
  });
}
