import assert from 'node:assert/strict';
import { once } from 'node:events';
import test from 'node:test';
import { makeServer } from './app.mjs';

test('health and routing', async t => {
  const server = makeServer().listen(0, '127.0.0.1');
  t.after(() => server.close());
  await once(server, 'listening');
  const base = 'http://127.0.0.1:' + server.address().port;
  assert.deepEqual(await (await fetch(base + '/health')).json(), { status: 'ok' });
  assert.equal((await fetch(base + '/unknown')).status, 404);
});
