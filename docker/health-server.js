// MRH-HermeScope health-server — single exposed port (7860).
// Pure Node stdlib (no npm deps). Proxies /hermes/* -> 9120, /code/* -> 8080.
const http = require('http');
const fs = require('fs');

const PORT = process.env.PORT || '7860';
const HERMES_PORT = process.env.HERMES_WEBAPP_PORT || '9120';
const CODE_PORT = process.env.CODE_PORT || '8080';
let MONITOR = '';
try { MONITOR = fs.readFileSync('/app/monitor.html', 'utf8'); } catch (e) { MONITOR = '<h1>MRH-HermeScope</h1>'; }

function proxy(req, res, targetPort, prefix) {
  const opts = {
    hostname: '127.0.0.1',
    port: targetPort,
    path: req.url,
    method: req.method,
    headers: Object.assign({}, req.headers, {
      'x-forwarded-prefix': prefix,
      'host': '127.0.0.1:' + targetPort,
    }),
  };
  const preq = http.request(opts, (pres) => {
    res.writeHead(pres.statusCode, pres.headers);
    pres.pipe(res);
  });
  preq.on('error', (e) => {
    if (!res.headersSent) res.writeHead(502, { 'content-type': 'text/plain' });
    res.end('Bad Gateway: ' + e.message);
  });
  req.pipe(preq);
}

function upgradeProxy(req, socket, head, targetPort, prefix) {
  const opts = {
    hostname: '127.0.0.1',
    port: targetPort,
    path: req.url,
    method: req.method,
    headers: Object.assign({}, req.headers, {
      'x-forwarded-prefix': prefix,
      'host': '127.0.0.1:' + targetPort,
    }),
  };
  const preq = http.request(opts);
  preq.on('upgrade', (pres, psocket, phead) => {
    socket.write('HTTP/1.1 101 Switching Protocols\r\n');
    for (const k of Object.keys(pres.headers)) {
      socket.write(k + ': ' + pres.headers[k] + '\r\n');
    }
    socket.write('\r\n');
    psocket.pipe(socket);
    socket.pipe(psocket);
    if (phead && phead.length) psocket.write(phead);
    if (head && head.length) socket.write(head);
  });
  preq.on('error', () => socket.destroy());
  preq.end();
}

const server = http.createServer((req, res) => {
  if (req.url === '/health' || req.url === '/health/') {
    res.setHeader('content-type', 'application/json');
    res.end(JSON.stringify({ ok: true, mrh: true, app: 'hermescope', uptime: process.uptime() }));
    return;
  }
  if (req.url === '/' || req.url === '/index.html') {
    res.setHeader('content-type', 'text/html; charset=utf-8');
    res.end(MONITOR);
    return;
  }
  if (req.url.startsWith('/hermes')) return proxy(req, res, HERMES_PORT, '/hermes');
  if (req.url.startsWith('/code')) return proxy(req, res, CODE_PORT, '/code');
  res.writeHead(404, { 'content-type': 'text/plain' });
  res.end('MRH-HermeScope: nothing here');
});

server.on('upgrade', (req, socket, head) => {
  if (req.url.startsWith('/hermes')) return upgradeProxy(req, socket, head, HERMES_PORT, '/hermes');
  if (req.url.startsWith('/code')) return upgradeProxy(req, socket, head, CODE_PORT, '/code');
  socket.destroy();
});

server.listen(PORT, '0.0.0.0', () => {
  console.log('[MRH] health-server listening on :' + PORT);
});
