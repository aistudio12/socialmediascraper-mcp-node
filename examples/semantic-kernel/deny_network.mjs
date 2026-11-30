// MIT. Optional test-only guard: blocks every outgoing socket in this process.
// Writes only a count to stderr, preserving MCP protocol stdout.
import net from 'node:net';
import {writeSync} from 'node:fs';
let blocked = 0;
net.Socket.prototype.connect = function () {
  blocked++;
  throw new Error('Outgoing network disabled for offline MCP verification');
};
process.on('exit', () => writeSync(2, `offline_network_guard_blocked=${blocked}\n`));
