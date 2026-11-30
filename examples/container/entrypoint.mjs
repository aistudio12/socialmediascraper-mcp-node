// Original MIT container entrypoint. Configuration is fixed, not read from environment.
import { serveStdio } from '@modelcontextprotocol/server/stdio';
import { createServer } from 'socialmediascraper-mcp';
const handle = serveStdio(() => createServer({enabled:false,apiKey:'',budgetUsd:'0'}), {
  onerror: () => process.stderr.write('MCP transport error; details omitted.\n')
});
process.on('SIGINT', () => void handle.close());
process.on('SIGTERM', () => void handle.close());
