// MIT. A loopback-only Node backend; serves Vue locally and allows three MCP tools.
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createLocalTools } from './local_mcp.mjs';

const base = path.dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);

async function bodyObject(req) {
  let size = 0;
  let overflow = false;
  let chunks = [];
  for await (const chunk of req) {
    size += chunk.length;
    if (size > 8192) { overflow = true; chunks = []; }
    else if (!overflow) chunks.push(chunk);
  }
  if (overflow) throw Object.assign(new Error('Input too large'), { status: 413 });
  try {
    const value = JSON.parse(Buffer.concat(chunks).toString('utf8'));
    if (!value || typeof value !== 'object' || Array.isArray(value)) throw new Error();
    return value;
  } catch { throw Object.assign(new Error('Expected JSON object'), { status: 400 }); }
}

export async function startServer({ node, cli, guard, port = 8768 }) {
  const { invoke, stats } = createLocalTools({ node, cli, guard });
  const json = (res, value, status = 200) => {
    res.writeHead(status, { 'content-type': 'application/json; charset=utf-8' });
    res.end(JSON.stringify(value));
  };
  const failure = (res, status) => json(res, { ok: false, error: 'Local input or planning error; input not echoed', provider_data_request_sent: false }, status);
  const server = createServer(async (req, res) => {
    try {
      const url = new URL(req.url, 'http://127.0.0.1');
      const staticFiles = {
        '/': [path.join(base, 'index.html'), 'text/html; charset=utf-8'],
        '/client.mjs': [path.join(base, 'client.mjs'), 'text/javascript; charset=utf-8'],
        '/vendor/vue.mjs': [path.join(path.dirname(require.resolve('vue/package.json')), 'dist/vue.esm-browser.prod.js'), 'text/javascript; charset=utf-8'],
      };
      if (req.method === 'GET' && staticFiles[url.pathname]) {
        const [file, type] = staticFiles[url.pathname];
        res.writeHead(200, { 'content-type': type }); res.end(await readFile(file)); return;
      }
      let result;
      if (req.method === 'GET' && url.pathname === '/api/catalog') {
        const query = url.searchParams.get('query') ?? '';
        if (query.length > 200) return failure(res, 400);
        result = await invoke('search_operations', { query, limit: 5 });
      } else if (req.method === 'GET' && url.pathname === '/api/operation') {
        const id = url.searchParams.get('operation_id') ?? '';
        if (!id || id.length > 100) return failure(res, 400);
        result = await invoke('inspect_operation', { operation_id: id });
      } else if (req.method === 'POST' && url.pathname === '/api/preview') {
        if (req.headers['content-type']?.split(';')[0].trim().toLowerCase() !== 'application/json') { req.resume(); return failure(res, 415); }
        const value = await bodyObject(req);
        if (typeof value.operation_id !== 'string' || value.operation_id.length < 1 || value.operation_id.length > 100
            || !value.parameters || typeof value.parameters !== 'object' || Array.isArray(value.parameters)
            || Object.keys(value).some(k => !['operation_id', 'parameters'].includes(k))) return failure(res, 400);
        result = await invoke('preview_request', { operation_id: value.operation_id, parameters: value.parameters, idempotency_key: 'vue-synthetic-preview-001' });
      } else { req.resume(); return failure(res, 404); }
      json(res, result, result.ok ? 200 : 422);
    } catch (exception) {
      if (!res.headersSent) failure(res, exception.status === 413 ? 413 : exception.status === 400 ? 400 : 500);
      else res.end();
    }
  });
  await new Promise((resolve, reject) => { server.once('error', reject); server.listen(port, '127.0.0.1', resolve); });
  return { server, stats };
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  if (!process.env.SMS_MCP_ENTRY) throw new Error('Set SMS_MCP_ENTRY to your installed fixed MCP src/cli.js');
  const { server } = await startServer({ node: process.execPath, cli: process.env.SMS_MCP_ENTRY, guard: process.env.SMS_MCP_GUARD });
  console.log('Local source example: http://127.0.0.1:8768/');
  process.once('SIGINT', () => {
    server.close();
    server.closeAllConnections();
  });
}
