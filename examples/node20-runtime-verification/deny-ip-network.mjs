import fs from 'node:fs';
import http from 'node:http';
import https from 'node:https';
import net from 'node:net';
import dns from 'node:dns';

const log = process.env.INTERFACE_NETWORK_GUARD_LOG;
let attempts = 0;
const save = () => fs.writeFileSync(log, JSON.stringify({ipNetworkDenied: true, blockedAttempts: attempts}));
const deny = () => { attempts++; save(); throw new Error('IP network denied in offline MCP interface check'); };
save();
process.on('exit', save);
http.request = deny;
http.get = deny;
https.request = deny;
https.get = deny;
globalThis.fetch = async () => deny();
dns.lookup = deny;
dns.resolve = deny;
const connect = net.Socket.prototype.connect;
net.Socket.prototype.connect = function (...args) {
  const first = args[0];
  if (typeof first === 'number' || (typeof first === 'string' && /^\d+$/.test(first)) ||
      (first && typeof first === 'object' && !first.path && ('port' in first || 'host' in first))) return deny();
  return connect.apply(this, args);
};
