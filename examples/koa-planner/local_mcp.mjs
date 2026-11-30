// MIT. Actual stdio MCP ownership used by the Koa local backend.
import { Client } from '@modelcontextprotocol/client';
import { StdioClientTransport } from '@modelcontextprotocol/client/stdio';
export function createLocalTools({ node, cli, guard }) {
  const stats = { started: 0, closed: 0, tools: [], childGuardCounts: [] };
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
    const client = new Client({ name: 'socialmediascraper-koa-planner', version: '0.0.0' });
    stats.started++;
    try {
      await client.connect(transport);
      const tools = (await client.listTools()).tools.map(t => t.name).sort();
      if (JSON.stringify(tools) !== JSON.stringify(['execute_request', 'inspect_operation', 'preview_request', 'search_operations'])) throw new Error('Unexpected fixed MCP contract');
      stats.tools.push(name);
      const wire = await client.callTool({ name, arguments: args });
      let data = wire.structuredContent;
      if (data === undefined) {
        try { data = JSON.parse(wire.content.find(x => x.type === 'text').text); }
        catch {
          if (!wire.isError) throw new Error('Unexpected MCP result encoding');
          data = { error: 'MCP rejected planning input', request_sent: false };
        }
      }
      return { ok: !wire.isError, tool: name, provider_data_request_sent: false, data };
    } finally {
      await client.close();
      stats.closed++;
      stats.childGuardCounts.push(...[...stderr.matchAll(/offline_network_guard_blocked=(\d+)/g)].map(x => Number(x[1])));
    }
  }

  return { invoke, stats };
}
