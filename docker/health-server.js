// MRH-HermeScope health-server — single exposed port (7860).
// Phase 0 skeleton: serves /health, / and reverses /hermes* -> 9120, /code* -> 8080.
const http = require('http');
const { createProxyMiddleware } = require('http-proxy-middleware');

const HERMES_WEBAPP_PORT = process.env.HERMES_WEBAPP_PORT || '9120';
const CODE_PORT = process.env.CODE_PORT || '8080';
const PORT = process.env.PORT || '7860';

const proxy = (target) => createProxyMiddleware({
  target,
  changeOrigin: true,
  ws: true,
  on: {
    proxyRes: (proxyRes, req) => {
      if (req.url.startsWith('/hermes')) proxyRes.headers['x-forwarded-prefix'] = '/hermes';
      if (req.url.startsWith('/code')) proxyRes.headers['x-forwarded-prefix'] = '/code';
    }
  }
});

const server = http.createServer((req, res) => {
  if (req.url === '/health' || req.url === '/health/') {
    res.setHeader('content-type','application/json');
    res.end(JSON.stringify({ ok:true, mrh:true, app:'hermescope', uptime:process.uptime() }));
    return;
  }
  if (req.url === '/' || req.url === '/index.html') {
    require('fs').createReadStream('/app/monitor.html').pipe(res);
    return;
  }
  if (req.url.startsWith('/hermes')) return proxy(`http://127.0.0.1:${HERMES_WEBAPP_PORT}`)(req,res);
  if (req.url.startsWith('/code')) return proxy(`http://127.0.0.1:${CODE_PORT}`)(req,res);
  res.writeHead(404, {'content-type':'text/plain'});
  res.end('MRH-HermeScope: nothing here');
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`[MRH] health-server listening on :${PORT}`);
});
