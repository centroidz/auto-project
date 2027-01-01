import { test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { makeServer } from './app.mjs';

const base = '/api/v1/products';
const sample = { name: 'Pen', description: 'Blue', price: 1.25, quantity: 4 };

async function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), 'products-'));
  const settings = { database: join(dir, 'test.sqlite'), origins: ['http://localhost:5173'], bodyLimit: 512 };
  let server;
  async function start() {
    server = makeServer(settings).listen(0, '127.0.0.1');
    await once(server, 'listening');
  }
  async function stop() {
    if (server.listening) await new Promise(resolve => server.close(resolve));
  }
  t.after(async () => {
    await stop();
    rmSync(dir, { recursive: true, force: true });
  });
  await start();
  async function request(method, path = base, data, headers = {}) {
    const body = typeof data === 'string' ? data : JSON.stringify(data);
    const url = 'http://127.0.0.1:' + server.address().port + path;
    const response = await fetch(url, { method, body, headers: { 'Content-Type': 'application/json', ...headers } });
    const text = await response.text();
    const json = text ? JSON.parse(text) : null;
    if (response.status >= 400 && method !== 'HEAD') {
      assert.equal(json.success, false);
      assert.ok(json.message && json.errors);
    }
    return { status: response.status, headers: response.headers, text, json };
  }
  return { request, async restart() { await stop(); await start(); } };
}

test('root, health, docs and allowed methods', async t => {
  const { request } = await fixture(t);
  assert.equal((await request('GET', '/')).json.service, '__APP_NAME__');
  assert.deepEqual((await request('GET', '/health')).json, { status: 'ok' });
  assert.ok((await request('GET', '/openapi.json')).json.paths[base].head);
  assert.equal((await request('GET', '/missing')).status, 404);
  assert.equal((await request('POST', '/')).status, 405);
  assert.equal((await request('DELETE')).status, 405);
  assert.equal((await request('POST', base + '/1')).status, 405);
  const head = await request('HEAD');
  assert.equal(head.status, 200);
  assert.equal(head.text, '');
  const options = await request('OPTIONS', base, undefined, { Origin: 'http://localhost:5173' });
  assert.equal(options.status, 204);
  assert.equal(options.text, '');
  assert.match(options.headers.get('allow'), /POST/);
  assert.equal(options.headers.get('access-control-allow-origin'), 'http://localhost:5173');
});

test('create, read, replace, patch, delete and handle missing products', async t => {
  const { request } = await fixture(t);
  const created = await request('POST', base, sample);
  assert.equal(created.status, 201);
  const path = created.headers.get('location');
  assert.equal(path, base + '/1');
  const original = created.json.data;
  assert.ok(original.created_at && original.updated_at);
  assert.deepEqual((await request('GET', path)).json.data, original);
  assert.deepEqual((await request('GET')).json.data, [original]);
  assert.equal((await request('PUT', path, { name: 'Book' })).status, 422);
  const replacement = { name: 'Book', description: '', price: 19.99, quantity: 8 };
  const updated = await request('PUT', path, replacement);
  assert.equal(updated.status, 200);
  assert.deepEqual(updated.json.data, { ...original, ...replacement, updated_at: updated.json.data.updated_at });
  const patch = await request('PATCH', path, { quantity: 0 });
  assert.equal(patch.status, 200);
  assert.deepEqual(patch.json.data, { ...updated.json.data, quantity: 0, updated_at: patch.json.data.updated_at });
  const deleted = await request('DELETE', path);
  assert.equal(deleted.status, 204);
  assert.equal(deleted.text, '');
  for (const method of ['GET', 'PUT', 'PATCH', 'DELETE']) {
    const body = ['PUT', 'PATCH'].includes(method) ? sample : undefined;
    assert.equal((await request(method, path, body)).status, 404);
  }
});

test('validation, conflicts and size limits', async t => {
  const { request } = await fixture(t);
  for (const fields of [{ name: '  ' }, { price: -1 }, { price: 1.234 }, { quantity: 1.5 }, { id: 2 }]) {
    assert.equal((await request('POST', base, { ...sample, ...fields })).status, 422);
  }
  assert.equal((await request('POST', base, '{')).status, 400);
  assert.equal((await request('POST', base, 'x'.repeat(513))).status, 413);
  assert.equal((await request('POST', base, sample)).status, 201);
  assert.equal((await request('POST', base, { ...sample, name: 'PEN' })).status, 409);
  for (const patch of [{}, { price: null }, { created_at: 'today' }]) {
    assert.equal((await request('PATCH', base + '/1', patch)).status, 422);
  }
  for (const suffix of ['/abc', '?limit=101', '?sort=1%20DESC', '?min_price=5&max_price=2']) {
    assert.equal((await request('GET', base + suffix)).status, 422);
  }
});

test('persistent filtered pages with deterministic sorting', async t => {
  const { request, restart } = await fixture(t);
  for (const [name, price, quantity] of [['Pen', 1, 1], ['Book', 4, 1], ['Bag', 5, 0], ['Cup', 3, 1]]) {
    await request('POST', base, { ...sample, name, price, quantity });
  }
  await restart();
  const result = await request('GET', base + '?search=BLUE&in_stock=true&min_price=2&max_price=5&sort=price&order=desc&page=2&limit=1');
  assert.deepEqual(result.json.pagination, { page: 2, limit: 1, total: 2, pages: 2 });
  assert.equal(result.json.data[0].name, 'Cup');
  assert.deepEqual((await request('GET', base + '?search=%25')).json.data, []);
});
