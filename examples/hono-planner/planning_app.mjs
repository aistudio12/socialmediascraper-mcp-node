// MIT. Node-only Hono adapter for offline MCP planning; no provider execution.
import { Hono } from 'hono';
import { validator } from 'hono/validator';
import { bodyLimit } from 'hono/body-limit';
import { HTTPException } from 'hono/http-exception';
import { Client } from '@modelcontextprotocol/client';
import { StdioClientTransport } from '@modelcontextprotocol/client/stdio';

export function createPlanner({ node, cli, guard }) {
  const app = new Hono();
  const stats = { started: 0, closed: 0, tools: [], childGuardCounts: [] };
  const error = (c, message, status = 400) => c.json({ ok: false, error: message, provider_data_request_sent: false }, status);

  async function invoke(name, args) {
    if (!['search_operations', 'inspect_operation', 'preview_request'].includes(name)) throw new Error('Unsupported planning tool');
    const transport = new StdioClientTransport({
      command: node,
      args: guard ? ['--import', guard, cli] : [cli],
      env: {
        SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS: 'false',
        SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD: '0',
        SOCIALMEDIASCRAPER_API_KEY: '',
      },
      stderr: 'pipe',
    });
    let stderr = '';
    transport.stderr?.on('data', chunk => { stderr += chunk.toString(); });
    const client = new Client({ name: 'socialmediascraper-hono-planner', version: '0.0.0' });
    stats.started++;
    try {
      await client.connect(transport);
      const tools = (await client.listTools()).tools.map(t => t.name).sort();
      if (JSON.stringify(tools) !== JSON.stringify(['execute_request', 'inspect_operation', 'preview_request', 'search_operations'])) throw new Error('Unexpected fixed MCP contract');
      stats.tools.push(name);
      const wire = await client.callTool({ name, arguments: args });
      const data = wire.structuredContent ?? JSON.parse(wire.content.find(x => x.type === 'text').text);
      return { ok: !wire.isError, tool: name, provider_data_request_sent: false, data };
    } finally {
      await client.close();
      stats.closed++;
      stats.childGuardCounts.push(...[...stderr.matchAll(/offline_network_guard_blocked=(\d+)/g)].map(x => Number(x[1])));
    }
  }

  app.onError((exception, c) => error(c, 'Local planner failed; input not echoed', exception instanceof HTTPException ? exception.status : 500));
  app.get('/', c => c.html('<!doctype html><html><head><meta charset="utf-8"><title>SocialMediaScraper Hono planner</title></head><body><h1>SocialMediaScraper offline request planning</h1><p><a href="https://socialmediascraper.org/">socialmediascraper.org</a> · <a href="https://socialmediascraper.org/docs/">API docs</a> · <a href="https://socialmediascraper.org/pricing/">Current pricing</a></p><p>Local metadata and synthetic previews are free. Real data needs customer credentials and prepaid credits. This Node example exposes no paid execution route.</p><p>GET /catalog, GET /operation/:id, POST /preview (JSON).</p></body></html>'));

  app.get('/catalog', validator('query', (value, c) => {
    const query = value.query ?? '';
    const rawLimit = value.limit ?? '5';
    if (typeof query !== 'string' || query.length > 200 || typeof rawLimit !== 'string' || !/^(?:[1-9]|1[0-9]|2[0-5])$/.test(rawLimit)) return error(c, 'Use query up to200 characters and integer limit1–25');
    return { query, limit: Number(rawLimit) };
  }), async c => c.json(await invoke('search_operations', c.req.valid('query'))));

  app.get('/operation/:id', async c => {
    const id = c.req.param('id');
    if (!id || id.length > 100) return error(c, 'Operation ID must contain1–100 characters');
    const result = await invoke('inspect_operation', { operation_id: id });
    return c.json(result, result.ok ? 200 : 422);
  });

  app.post('/preview',
    bodyLimit({ maxSize: 8192, onError: c => error(c, 'Request body exceeds8192 bytes', 413) }),
    async (c, next) => {
      if (c.req.header('content-type')?.split(';')[0].trim().toLowerCase() !== 'application/json') return error(c, 'Use application/json', 415);
      await next();
    },
    validator('json', (value, c) => {
      if (!value || typeof value !== 'object' || Array.isArray(value)
          || typeof value.operation_id !== 'string' || value.operation_id.length < 1 || value.operation_id.length > 100
          || !value.parameters || typeof value.parameters !== 'object' || Array.isArray(value.parameters)
          || Object.keys(value).some(k => !['operation_id', 'parameters'].includes(k))) return error(c, 'Expected operation_id and a parameters object; no credentials or execution fields');
      return { operation_id: value.operation_id, parameters: value.parameters, idempotency_key: 'hono-synthetic-preview-001' };
    }),
    async c => {
      const result = await invoke('preview_request', c.req.valid('json'));
      return c.json(result, result.ok ? 200 : 422);
    });
  return { app, stats };
}
