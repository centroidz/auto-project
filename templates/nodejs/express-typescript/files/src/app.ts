import express from 'express';

const app = express();
app.disable('x-powered-by');
app.get('/', (_req, res) => res.json({ service: '__APP_NAME__', example: '/api/v1/hello/world' }));
app.get('/health', (_req, res) => res.json({ status: 'ok' }));
app.get('/api/v1/hello/:name', (req, res) => {
  const name = req.params.name.trim();
  if (!name || name.length > 80) {
    res.status(422).json({ error: 'Use a name of 1 to 80 characters' });
    return;
  }
  res.json({ message: 'Hello, ' + name + '!' });
});
app.use((_req, res) => res.status(404).json({ error: 'Not found' }));
export default app;
