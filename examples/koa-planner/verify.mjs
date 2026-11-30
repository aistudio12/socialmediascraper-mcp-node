// MIT. Actual Koa HTTP and MCP stdio checks; no mocked tool results.
import assert from 'node:assert/strict';
import path from 'node:path';
import net from 'node:net';
let externalAttempts = 0, loopbackConnections = 0;
const realConnect = net.Socket.prototype.connect;
net.Socket.prototype.connect = function (...args) {
  const first = Array.isArray(args[0]) ? args[0] : args;
  const options = first[0];
  const host = typeof options === 'object' ? (options.host ?? options.hostname) : first[1];
  if (!['127.0.0.1', '::1'].includes(host)) { externalAttempts++; throw new Error('Non-loopback network blocked in verification'); }
  loopbackConnections++; return realConnect.apply(this, args);
};
import { fileURLToPath } from 'node:url';
import { startServer } from './server.mjs';
const base = path.dirname(fileURLToPath(import.meta.url));
assert.ok(process.env.SMS_MCP_ENTRY);
const { app, server, stats, audit } = await startServer({ port: 0, node: process.execPath, cli: process.env.SMS_MCP_ENTRY, guard: path.join(base, 'deny_network.mjs') });
const origin = `http://127.0.0.1:${server.address().port}`;
let requests = 0;
let concurrentBatch = false;
async function request(body, expected = 200, type = 'application/json', route = '/plan', method = 'POST') {
  requests++;
  const r = await fetch(origin + route, { method, headers: { 'content-type': type }, ...(method === 'GET' ? {} : { body: typeof body === 'string' ? body : JSON.stringify(body) }) });
  assert.equal(r.status, expected);
  assert.equal(r.headers.get('cache-control'), 'no-store');
  const value = route === '/' ? await r.text() : await r.json();
  if (value.request_id) assert.equal(value.request_id, r.headers.get('x-request-id'));
  // Every success is observed after its owned client has closed.
  if (!concurrentBatch) assert.equal(stats.started, stats.closed);
  return value;
}
try {
  assert.match(await request(null, 200, 'application/json', '/', 'GET'), /href="https:\/\/socialmediascraper.org\/"/);
  const catalog = await request({ action: 'search' }); assert.equal(catalog.data.total, 197);
  const selected = await request({ action: 'search', query: 'tiktok' }); assert.equal(selected.data.total, 28);
  assert.equal((await request({ action: 'inspect', operation_id: 'tiktok_profile' })).ok, true);
  assert.equal((await request({ action: 'preview', operation_id: 'tiktok_profile', parameters: { handle: 'synthetic_example' } })).data.request_sent, false);
  await request({ action: 'preview', operation_id: 'tiktok_profile', parameters: { invented: true } }, 422);
  // Real simultaneous HTTP requests, each with a genuine independently owned child.
  concurrentBatch = true;
  const concurrent = await Promise.all([0, 1, 2].map(i => request({ action: 'preview', operation_id: 'tiktok_profile', parameters: { handle: `synthetic_${i}` } })));
  concurrentBatch = false;
  assert.equal(stats.started, stats.closed);
  assert.equal(new Set(concurrent.map(x => x.request_id)).size, 3);
  assert.equal(stats.started, 8);
  for (const [body, status, type, route, method] of [
    ['{bad JSON', 400], [[], 400], [{ action: 'execute' }, 400],
    [{ action: 'search', unexpected: 'not_reflected' }, 400],
    [{ action: 'inspect' }, 400], [{ action: 'preview', operation_id: 'tiktok_profile', parameters: [] }, 400],
    ['{"action":"preview","operation_id":"tiktok_profile","parameters":{"x":1e999}}', 400],
    [{ action: 'search', query: 'x'.repeat(101) }, 400], ['x'.repeat(8193), 413],
    ['{}', 415, 'text/plain'], [null, 404, 'application/json', '/execute_request', 'GET'],
    [null, 405, 'application/json', '/plan', 'GET']
  ]) {
    const result = await request(body, status, type, route, method);
    assert.equal(result.ok, false); assert.ok(!JSON.stringify(result).includes('not_reflected'));
  }
  assert.equal(stats.started, 8); assert.equal(stats.closed, 8);
  assert.equal(stats.childGuardCounts.length, 8); assert.ok(stats.childGuardCounts.every(n => n === 0));
  assert.equal(audit.length, 8); assert.ok(audit.every(x => x.before === x.after));
  assert.equal(new Set(audit.map(x => x.before)).size, 8);
  assert.equal(app.currentContext, undefined);
  assert.equal(externalAttempts, 0);
  console.log(JSON.stringify({ externalAttempts, loopbackConnections, actualLoopbackHttp: true, requests, mcpStats: stats, contextAudit: audit, concurrentRequestCount: 3, invalidRequestsBeforeAdditionalSpawn: 12, noContextOutsideRequest: true, providerCalls: 0, modelCalls: 0, paidCalls: 0 }));
} finally { await new Promise(resolve => { server.close(resolve); server.closeAllConnections(); }); }
