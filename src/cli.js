#!/usr/bin/env node
import { serveStdio } from '@modelcontextprotocol/server/stdio';
import { createServer } from './server.js';
// stdout is reserved for the SDK's MCP protocol. No credentials or arguments are logged.
if (Number(process.versions.node.split('.')[0]) < 20) {
  process.stderr.write('SocialMediaScraper requires Node.js 20 or newer.\n');
  process.exit(1);
}
const handle=serveStdio(()=>createServer(),{onerror:()=>process.stderr.write('MCP transport error; details omitted.\n')});
process.on('SIGINT',()=>void handle.close());
process.on('SIGTERM',()=>void handle.close());
