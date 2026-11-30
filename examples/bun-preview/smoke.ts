// Original MIT consumer example; release-runtime compatibility, not a Bun patch.
import assert from 'node:assert/strict';
import { Client } from '@modelcontextprotocol/client';
import { StdioClientTransport } from '@modelcontextprotocol/client/stdio';

const IMAGE = 'ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862';
const isolated = process.argv.includes('--isolated');
let checks = 0;
function check(value: unknown, message: string) { assert.ok(value, message); checks++; }
check(Bun.version === '1.4.5', 'This example is checked against Bun 1.4.5');
if (isolated) {
  for (const family of ['-4', '-6']) {
    const result = Bun.spawnSync(['ip', '-j', family, 'route'], { stdout: 'pipe', stderr: 'pipe' });
    assert.equal(result.exitCode, 0, 'Read actual client network-namespace route table');
    assert.deepEqual(JSON.parse(new TextDecoder().decode(result.stdout)), [], 'Isolated client has no routes');
    checks++;
  }
}
const container = `sms-bun-preview-${process.pid}`;
const transport = new StdioClientTransport({
  command: 'docker',
  args: ['run', '--name', container, '--rm', '-i', '--network=none', '--read-only',
    '--cap-drop=ALL', '--security-opt=no-new-privileges', IMAGE],
  stderr: 'pipe',
});
let stderr = '';
transport.stderr?.on('data', chunk => { stderr += String(chunk); });
const client = new Client({ name: 'socialmediascraper-bun-consumer', version: '0.1.0' });
const unpack = (result: any) => JSON.parse(result.content.find((x: any) => x.type === 'text').text);
const input = (suffix: string) => ({
  operation_id: 'tiktok_profile', parameters: { handle: `synthetic_${suffix}` },
  idempotency_key: `bun-synthetic-${suffix}`,
});
try {
  await client.connect(transport);
  const tools = await client.listTools();
  assert.deepEqual(tools.tools.map(x => x.name).sort(), ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']); checks++;
  const found = unpack(await client.callTool({ name: 'search_operations', arguments: { limit: 1 } }));
  check(found.total === 197 && found.request_sent === false, 'Dated catalog discovery, not a data query');
  const operation = unpack(await client.callTool({ name: 'inspect_operation', arguments: { operation_id: 'tiktok_profile' } }));
  check(Boolean(operation.input_schema.properties.handle), 'Operation-specific input schema');
  const plan = unpack(await client.callTool({ name: 'preview_request', arguments: input('single') }));
  check(plan.request_sent === false, 'Preview sends no data request');
  check(new URL(plan.url).searchParams.get('handle') === 'synthetic_single', 'Synthetic input retained in planned URL');
  check(plan.idempotency_key === 'bun-synthetic-single', 'Idempotency value retained');
  check(Boolean(plan.price_version) && plan.estimated_unit_usd !== undefined, 'Dated cost metadata retained');
  const unknown = await client.callTool({ name: 'inspect_operation', arguments: { operation_id: 'synthetic_unknown_operation' } });
  check(unknown.isError === true, 'Unknown operation returns an error');
  const invalid = await client.callTool({ name: 'preview_request', arguments: { ...input('invalid'), parameters: { handle: 'synthetic_invalid', unknown_field: true } } });
  check(invalid.isError === true, 'Unexpected operation parameter rejected');
  const blocked = await client.callTool({ name: 'execute_request', arguments: {
    ...input('blocked'), confirmed_unit_usd: plan.estimated_unit_usd,
    confirmed_price_version: plan.price_version, confirm_paid_request: true,
  } });
  check(blocked.isError === true && /disabled/i.test(unpack(blocked).error), 'Fixed image refuses execution');
  const suffixes = ['parallel-a', 'parallel-b', 'parallel-c'];
  const results = await Promise.all(suffixes.map(async suffix => unpack(await client.callTool({ name: 'preview_request', arguments: input(suffix) }))));
  for (const [i, result] of results.entries()) {
    const suffix = suffixes[i];
    check(result.request_sent === false
      && result.idempotency_key === `bun-synthetic-${suffix}`
      && new URL(result.url).searchParams.get('handle') === `synthetic_${suffix}`,
    'Parallel replies retain their matching synthetic inputs');
  }
} finally {
  await client.close();
  const cleanup = Bun.spawnSync(['docker', 'ps', '-q', '--filter', `name=^/${container}$`], { stdout: 'pipe', stderr: 'pipe' });
  assert.equal(cleanup.exitCode, 0, 'Docker cleanup observation succeeded');
  check(new TextDecoder().decode(cleanup.stdout).trim() === '', 'Closing MCP client removes its stdio container');
}
check(stderr.length === 0, 'No server stderr during this tested path');
console.log(`BUN_MCP_PREVIEW_OK checks=${checks} bun=${Bun.version} isolatedClientNamespace=${isolated} providerKeys=0 paidCalls=0`);
