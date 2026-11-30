// Original MIT example. No Agent, model, VoltOps account, or provider key.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
// Set by npm test before the dynamic import: production mode avoids the SDK's
// non-production models.dev registry auto-refresh. The network guard remains active.
assert.equal(process.env.NODE_ENV, 'production', 'Run npm test with NODE_ENV=production');
const { MCPConfiguration } = await import('@voltagent/core');
const IMAGE = 'ghcr.io/aistudio12/socialmediascraper-mcp-preview@sha256:40e5a9a8cf32412ad04128d8b7176b04261ac8a72e9fba27d9090740c3cd2862';
const allowed = new Set(['search_operations', 'inspect_operation', 'preview_request']);
const container = `sms-voltagent-preview-${process.pid}`;
const config = new MCPConfiguration({
  servers: {
    preview: {
      type: 'stdio', command: 'docker',
      args: ['run', '--name', container, '--rm', '-i', '--network=none', '--read-only',
        '--cap-drop=ALL', '--security-opt=no-new-privileges', IMAGE],
      timeout: 15000,
    },
  },
  authorization: {
    filterOnDiscovery: true,
    checkOnExecution: true,
    can: ({ toolName }) => allowed.has(toolName),
  },
});
let checks = 0;
function check(value, message) { assert.ok(value, message); checks++; }
// VoltAgent 2.11.1 wraps the MCP CallToolResult in its content property.
function resultOf(value) {
  const result = value?.content && !Array.isArray(value.content) ? value.content : value;
  assert.ok(Array.isArray(result?.content), 'Expected an MCP CallToolResult');
  return { result, data: JSON.parse(result.content.find(x => x.type === 'text').text) };
}
try {
  const tools = await config.getTools();
  assert.deepEqual(tools.map(t => t.name).sort(), [...allowed].map(n => `preview_${n}`).sort()); checks++;
  const byName = Object.fromEntries(tools.map(t => [t.name, t]));
  const raw = await config.getRawTools();
  check(Object.keys(raw).length === 4, 'Server advertises four tools; discovery exposes only three');
  check(Boolean(raw['preview.inspect_operation'].inputSchema.properties.operation_id), 'Actual raw tool schema');
  const search = resultOf(await byName.preview_search_operations.execute({ limit: 1 }));
  check(search.data.total === 197 && search.data.request_sent === false, 'Dated 197-operation catalog, offline discovery');
  const inspected = resultOf(await byName.preview_inspect_operation.execute({ operation_id: 'tiktok_profile' }));
  check(Boolean(inspected.data.input_schema.properties.handle), 'Operation-specific required input information');
  const args = { operation_id: 'tiktok_profile', parameters: { handle: 'synthetic_handle' }, idempotency_key: 'voltagent-synthetic-001' };
  const preview = resultOf(await byName.preview_preview_request.execute(args));
  check(preview.data.request_sent === false, 'Synthetic request plan only');
  check(preview.data.estimated_unit_usd !== undefined && Boolean(preview.data.price_version), 'Dated cost metadata is surfaced, not a billing guarantee');
  const unknown = resultOf(await byName.preview_inspect_operation.execute({ operation_id: 'synthetic_unknown_operation' }));
  check(unknown.result.isError === true, 'Unknown operation returns a tool error');
  const invalid = resultOf(await byName.preview_preview_request.execute({ ...args, parameters: { handle: 'synthetic_handle', unknown_field: true } }));
  check(invalid.result.isError === true, 'Unknown operation parameter rejected by server');
  allowed.delete('preview_request');
  await assert.rejects(() => byName.preview_preview_request.execute(args), /not authorized|denied|authorization/i); checks++;
  allowed.add('preview_request');
  // Raw client access is not claimed to inherit the configuration's policy.
  // The fixed container entrypoint independently disables paid execution.
  const client = await config.getClient('preview');
  const blocked = resultOf(await client.callTool({ name: 'execute_request', arguments: {
    ...args, confirmed_unit_usd: preview.data.estimated_unit_usd,
    confirmed_price_version: preview.data.price_version, confirm_paid_request: true,
  } }));
  check(blocked.result.isError === true && /disabled/i.test(blocked.data.error), 'Container rejects execution despite synthetic confirmation');
  check(globalThis.__smsNetworkGuard?.attempts === 0, 'No outbound Node socket attempts during the tested process');
} finally {
  await config.disconnect();
  const running = execFileSync('docker', ['ps', '-q', '--filter', `name=^/${container}$`], { encoding: 'utf8' }).trim();
  check(running === '', 'Disconnect removes the stdio container');
}
console.log(`VOLTAGENT_MCP_PREVIEW_OK checks=${checks} NodeSocketAttempts=${globalThis.__smsNetworkGuard.attempts} providerKeys=0 paidCalls=0`);
