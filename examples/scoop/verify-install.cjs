// Original MIT verifier for the actual installed app, not a mocked dependency tree.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const app = process.argv[2];
const expected = process.argv[3];
assert.ok(app && expected, 'Pass installed app directory and expected shrinkwrap');
const lock = JSON.parse(fs.readFileSync(expected, 'utf8'));
assert.deepEqual(JSON.parse(fs.readFileSync(path.join(app, 'npm-shrinkwrap.json'), 'utf8')), lock);
let count = 0;
for (const [relative, entry] of Object.entries(lock.packages)) {
  if (!relative || entry.dev) continue;
  const installed = JSON.parse(fs.readFileSync(path.join(app, relative, 'package.json'), 'utf8'));
  assert.equal(installed.version, entry.version, relative);
  count++;
}
console.log(`SCOOP_DEPENDENCY_LOCK_OK productionPackages=${count}`);
