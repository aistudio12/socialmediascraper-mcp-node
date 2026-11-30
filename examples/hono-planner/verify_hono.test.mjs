// MIT. Native Hono Request/Response tests against genuine stdio MCP sessions.
import test from 'node:test';
import assert from 'node:assert/strict';
import net from 'node:net';
import { fileURLToPath } from 'node:url';
import { createPlanner } from './planning_app.mjs';

let parentSocketAttempts = 0;
net.Socket.prototype.connect = function () {
  parentSocketAttempts++;
  throw new Error('No parent outgoing sockets allowed in offline Hono tests');
};

test('real Hono routing, validators, bounded body and local MCP planning', async () => {
  assert.ok(process.env.SMS_MCP_ENTRY, 'Set SMS_MCP_ENTRY to the installed fixed src/cli.js');
  const { app, stats } = createPlanner({
    node: process.execPath,
    cli: process.env.SMS_MCP_ENTRY,
    guard: fileURLToPath(new URL('./deny_network.mjs', import.meta.url)),
  });
  const home = await app.request('/');
  assert.equal(home.status, 200);
  assert.match(await home.text(), /href="https:\/\/socialmediascraper\.org\/"/);
  assert.equal(stats.started, 0);
  const catalog = await (await app.request('/catalog')).json();
  assert.equal(catalog.data.total, 197);
  const search = await (await app.request('/catalog?query=tiktok&limit=1')).json();
  assert.equal(search.ok, true);
  const operation = await (await app.request('/operation/tiktok_profile')).json();
  assert.ok(operation.data.input_schema.properties.handle);
  const jsonPost = value => ({ method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(value) });
  const preview = await (await app.request('/preview', jsonPost({ operation_id: 'tiktok_profile', parameters: { handle: 'synthetic_example' } }))).json();
  assert.equal(preview.ok, true);
  assert.equal(preview.data.request_sent, false);
  const invalidNested = await app.request('/preview', jsonPost({ operation_id: 'tiktok_profile', parameters: { unknown_parameter: 'synthetic' } }));
  assert.equal(invalidNested.status, 422);
  assert.equal((await invalidNested.json()).ok, false);
  const unknown = await app.request('/operation/not_a_real_operation');
  assert.equal(unknown.status, 422);
  const before = stats.started;
  const rejected = [];
  for (const [url, init, expected] of [
    ['/catalog?limit=26', {}, 400],
    ['/catalog?limit=five', {}, 400],
    ['/execute_request', {}, 404],
    ['/preview', { method: 'POST', body: '{}' }, 415],
    ['/preview', { method: 'POST', headers: { 'content-type': 'application/json' }, body: 'malformed_synthetic_noecho' }, 400],
    ['/preview', jsonPost({ operation_id: 'tiktok_profile', parameters: [] }), 400],
    ['/preview', jsonPost({ operation_id: 'tiktok_profile', parameters: {}, api_key: 'synthetic_forbidden' }), 400],
    ['/preview', { method: 'POST', headers: { 'content-type': 'application/json' }, body: ' '.repeat(8193) }, 413],
  ]) {
    const response = await app.request(url, init);
    assert.equal(response.status, expected);
    assert.doesNotMatch(await response.text(), /malformed_synthetic_noecho|synthetic_forbidden/);
    rejected.push(expected);
    assert.equal(stats.started, before);
  }
  assert.equal(before, 6);
  assert.equal(stats.closed, 6);
  assert.deepEqual(stats.childGuardCounts, [0, 0, 0, 0, 0, 0]);
  assert.equal(parentSocketAttempts, 0);
  console.log('HONO_VALIDATION=' + JSON.stringify({
    catalogTotal: catalog.data.total, syntheticPreview: preview, rejectedHttpStatuses: rejected,
    stats, parentSocketAttempts, nativeAppRequest: true, httpListenerTested: false,
    modelCalls: 0, providerCalls: 0, paidCalls: 0,
  }));
});
