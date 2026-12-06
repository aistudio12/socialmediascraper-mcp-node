import {createRequire} from 'node:module';
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';

const dir = path.dirname(fileURLToPath(import.meta.url));
assert.equal(process.versions.node.split('.')[0], '20', 'Run this check using the Node 20 executable you intend to verify');
const prefix = path.resolve(process.argv[2] || '.');
const output = path.resolve(process.argv[3] || './node20-verification-output');
await fs.mkdir(output, {recursive: true});
const req = createRequire(prefix + '/package.json');
const {Client} = await import(req.resolve('@modelcontextprotocol/client'));
const {StdioClientTransport} = await import(req.resolve('@modelcontextprotocol/client/stdio'));
const packageRoot = prefix + '/node_modules/socialmediascraper-mcp';
const pkg = JSON.parse(await fs.readFile(packageRoot + '/package.json', 'utf8'));
const sdk = JSON.parse(await fs.readFile(prefix + '/node_modules/@modelcontextprotocol/client/package.json', 'utf8'));
const transport = new StdioClientTransport({
  command: process.execPath,
  args: ['--import', dir + '/deny-ip-network.mjs', packageRoot + '/' + pkg.bin['socialmediascraper-mcp']],
  env: {PATH: '/usr/bin:/bin', HOME: output, SOCIALMEDIASCRAPER_API_KEY: '',
    SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS: 'false', SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD: '0',
    INTERFACE_NETWORK_GUARD_LOG: output + '/interface-network-guard.json'},
  stderr: 'pipe',
});
let stderr = '';
transport.stderr.on('data', data => { stderr += data.toString(); });
const client = new Client({name: 'socialmediascraper-offline-interface-verification', version: '1.0.0'});
const unpack = value => JSON.parse(value.content.find(c => c.type === 'text').text);
const proof = {observedAt: new Date().toISOString(), node: process.version, sdk: sdk.version,
  packageVersion: pkg.version, setupScope: 'Caller-provided prefix; installation provenance must be verified separately', platform: process.platform, arch: process.arch,
  providerCalls: 0, modelCalls: 0, paidCalls: 0, browserCalls: 0};
try {
  await client.connect(transport, {timeout: 15000});
  proof.initialize = {success: true, serverInfo: client.getServerVersion(), capabilities: client.getServerCapabilities?.()};
  const tools = await client.listTools();
  assert.deepEqual(tools.tools.map(t => t.name).sort(), ['execute_request', 'inspect_operation', 'preview_request', 'search_operations']);
  proof.toolsList = tools;
  const search = unpack(await client.callTool({name: 'search_operations', arguments: {limit: 1}}));
  assert.equal(search.total, 197);
  assert.equal(search.request_sent, false);
  const inspection = unpack(await client.callTool({name: 'inspect_operation', arguments: {operation_id: 'tiktok_profile'}}));
  assert.ok(inspection.input_schema.properties.handle);
  const preview = unpack(await client.callTool({name: 'preview_request', arguments: {
    operation_id: 'tiktok_profile', parameters: {handle: 'synthetic_example'}, idempotency_key: 'offline-interface-preview-example'}}));
  assert.equal(preview.request_sent, false);
  const blocked = await client.callTool({name: 'execute_request', arguments: {
    operation_id: 'tiktok_profile', parameters: {handle: 'synthetic_example'},
    idempotency_key: 'offline-interface-disabled-example', confirmed_unit_usd: preview.estimated_unit_usd,
    confirmed_price_version: preview.price_version, confirm_paid_request: true}});
  assert.equal(blocked.isError, true);
  assert.match(unpack(blocked).error, /disabled/i);
  proof.offlineCalls = {operationCount: search.total, inspectionPassed: true,
    syntheticUnsentPreview: preview, defaultDisabledError: unpack(blocked)};
  proof.toolCallCount = 4;
  proof.state = 'passed';
} finally {
  await client.close();
  await fs.writeFile(output + '/interface-stderr.txt', stderr);
}
proof.networkGuard = JSON.parse(await fs.readFile(output + '/interface-network-guard.json', 'utf8'));
assert.equal(proof.networkGuard.blockedAttempts, 0);
await fs.writeFile(output + '/actual-local-interface-proof.json', JSON.stringify(proof, null, 2));
console.log(JSON.stringify({state: proof.state, serverInfo: proof.initialize.serverInfo,
  tools: proof.toolsList.tools.map(t => t.name), calls: 4, networkAttempts: 0, providerCalls: 0}));
