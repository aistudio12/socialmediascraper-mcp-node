// Test-only diagnostic: refuse outbound Node socket connections in this process.
// This is not an OS sandbox, and does not cover Docker daemon/image setup.
const net = require('node:net');
const state = { attempts: 0 };
globalThis.__smsNetworkGuard = state;
net.Socket.prototype.connect = function () {
  state.attempts++;
  throw new Error('Test forbids outbound Node socket connections');
};
