// MIT. Loopback planning example: no HTTP route dispatches execute_request.
import Koa from 'koa';
import { bodyParser } from '@koa/bodyparser';
import { pathToFileURL } from 'node:url';
import { createLocalTools } from './local_mcp.mjs';

const plain = v => v !== null && typeof v === 'object' && !Array.isArray(v);
function finiteTree(v, depth = 0) {
  if (depth > 12) return false;
  if (typeof v === 'number') return Number.isFinite(v);
  if (Array.isArray(v)) return v.every(x => finiteTree(x, depth + 1));
  if (plain(v)) return Object.values(v).every(x => finiteTree(x, depth + 1));
  return v === null || ['string', 'boolean'].includes(typeof v);
}
function validate(body) {
  if (!plain(body) || !['search', 'inspect', 'preview'].includes(body.action)) return false;
  const fields = { search: ['action', 'query'], inspect: ['action', 'operation_id'], preview: ['action', 'operation_id', 'parameters'] }[body.action];
  if (Object.keys(body).some(k => !fields.includes(k))) return false;
  if (body.action === 'search') return body.query === undefined || (typeof body.query === 'string' && body.query.length <= 100);
  if (typeof body.operation_id !== 'string' || !/^[a-z0-9_]{1,100}$/.test(body.operation_id)) return false;
  return body.action !== 'preview' || (plain(body.parameters) && finiteTree(body.parameters));
}
export function createPlanner(options) {
  const app = new Koa({ asyncLocalStorage: true });
  const tools = createLocalTools(options);
  const audit = [];
  let sequence = 0;
  app.use(async (ctx, next) => {
    ctx.state.requestId = `local-${++sequence}`;
    ctx.set('X-Request-ID', ctx.state.requestId);
    ctx.set('Cache-Control', 'no-store');
    try { await next(); }
    catch (error) {
      options.onError?.(error);
      const status = [400, 413, 415].includes(error.status) ? error.status : 500;
      ctx.status = status;
      ctx.body = { ok: false, error: status === 500 ? 'Local planning failed' : 'Invalid planning input', provider_data_request_sent: false };
    }
  });
  app.use(async (ctx, next) => {
    if (ctx.method === 'GET' && ctx.path === '/') {
      ctx.type = 'html';
      ctx.body = '<!doctype html><title>SocialMediaScraper Koa planner</title><h1>Local Koa request planner</h1><p><a href="https://socialmediascraper.org/">SocialMediaScraper</a> · <a href="https://socialmediascraper.org/docs/">API documentation</a> · <a href="https://socialmediascraper.org/pricing/">Pricing</a></p><p>POST JSON to /plan. Search, inspect, or preview only. No data requests are executed. Real API data requires your own key and prepaid credits.</p>';
      return;
    }
    if (ctx.path !== '/plan') { ctx.status = 404; ctx.body = { ok: false, error: 'Unknown local route' }; return; }
    if (ctx.method !== 'POST') { ctx.status = 405; ctx.set('Allow', 'POST'); ctx.body = { ok: false, error: 'Use POST JSON' }; return; }
    if (!ctx.is('application/json')) ctx.throw(415);
    await next();
  });
  app.use(bodyParser({ enableTypes: ['json'], jsonLimit: '8kb', jsonStrict: true }));
  async function planCurrentRequest() {
    // No ctx argument: this service deliberately resolves Koa's current context.
    const ctx = app.currentContext;
    const before = ctx?.state.requestId;
    if (!ctx || !validate(ctx.request.body)) ctx?.throw(400);
    if (!ctx) throw new Error('Planning outside a Koa request');
    const { action, query, operation_id, parameters } = ctx.request.body;
    const name = { search: 'search_operations', inspect: 'inspect_operation', preview: 'preview_request' }[action];
    const args = action === 'search' ? { query: query ?? '' } : action === 'inspect' ? { operation_id } : { operation_id, parameters, idempotency_key: `koa-synthetic-${before}` };
    const result = await tools.invoke(name, args); // invoke closes stdio before resolving
    const after = app.currentContext?.state.requestId;
    if (before !== after || app.currentContext !== ctx) throw new Error('Request context changed');
    audit.push({ before, after, action });
    return { ...result, request_id: before };
  }
  app.use(async ctx => {
    const result = await planCurrentRequest();
    ctx.status = result.ok ? 200 : 422;
    ctx.body = result;
  });
  return { app, stats: tools.stats, audit };
}
export async function startServer({ port = 3000, ...options }) {
  const planner = createPlanner(options);
  const server = planner.app.listen(port, '127.0.0.1');
  await new Promise((resolve, reject) => { server.once('listening', resolve); server.once('error', reject); });
  return { ...planner, server };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (!process.env.SMS_MCP_ENTRY) throw new Error('Set SMS_MCP_ENTRY to the installed fixed adapter CLI');
  const { server } = await startServer({ node: process.execPath, cli: process.env.SMS_MCP_ENTRY });
  console.log(`Koa planner: http://127.0.0.1:${server.address().port}`);
}
