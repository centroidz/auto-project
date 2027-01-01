import { createServer } from 'node:http';

const routes = new Map([
  ['/', { service: '__APP_NAME__', health: '/health' }],
  ['/health', { status: 'ok' }]
]);

export function makeServer() {
  return createServer((req, res) => {
    const result = routes.get(req.url.split('?')[0]);
    const status = !result ? 404 : ['GET', 'HEAD'].includes(req.method) ? 200 : 405;
    if (status === 405) res.setHeader('Allow', 'GET, HEAD');
    res.writeHead(status, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify(status === 200 ? result : { error: status === 404 ? 'Not found' : 'Method not allowed' }));
  });
}
