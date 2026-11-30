// MIT. Actual XState actors, guards, invoked Promise logic and real MCP stdio.
import test from 'node:test';
import assert from 'node:assert/strict';
import net from 'node:net';
import { fileURLToPath } from 'node:url';
import { createActor, waitFor } from 'xstate';
import { createPlanningMachine } from './planning_machine.mjs';

let parentSocketAttempts = 0;
net.Socket.prototype.connect = function () { parentSocketAttempts++; throw new Error('Offline test prohibits parent sockets'); };

test('ordered offline planning and genuine MCP failures, without paid transitions', async () => {
  assert.ok(process.env.SMS_MCP_ENTRY);
  const { machine, stats } = createPlanningMachine({ node: process.execPath, cli: process.env.SMS_MCP_ENTRY, guard: fileURLToPath(new URL('./deny_network.mjs', import.meta.url)) });
  const histories = [];
  function start() {
    const actor = createActor(machine);
    const history = [];
    histories.push(history);
    actor.subscribe(snapshot => {
      history.push(snapshot.value);
      assert.equal(snapshot.can({ type: 'EXECUTE' }), false);
    });
    actor.start();
    return actor;
  }
  const settled = (actor, state) => waitFor(actor, s => s.matches(state), { timeout: 15000 });
  const happy = start();
  happy.send({ type: 'PREVIEW', parameters: { handle: 'synthetic_example' } });
  happy.send({ type: 'SEARCH', query: '', limit: 26 });
  assert.equal(stats.started, 0);
  assert.equal(happy.getSnapshot().value, 'idle');
  happy.send({ type: 'SEARCH', query: '', limit: 5 });
  assert.equal(happy.getSnapshot().can({ type: 'PREVIEW', parameters: {} }), false);
  await settled(happy, 'selecting');
  assert.equal(happy.getSnapshot().context.catalog.data.total, 197);
  happy.send({ type: 'SELECT', operationId: '' });
  assert.equal(happy.getSnapshot().value, 'selecting');
  happy.send({ type: 'SELECT', operationId: 'tiktok_profile' });
  await settled(happy, 'ready');
  assert.ok(happy.getSnapshot().context.operation.data.input_schema.properties.handle);
  happy.send({ type: 'PREVIEW', parameters: [] });
  assert.equal(stats.started, 2);
  happy.send({ type: 'PREVIEW', parameters: { handle: 'synthetic_example' } });
  await settled(happy, 'planned');
  const preview = happy.getSnapshot().context.preview;
  assert.equal(preview.data.request_sent, false);
  happy.send({ type: 'EXECUTE' });
  assert.equal(happy.getSnapshot().value, 'planned');
  assert.equal(stats.started, 3);
  happy.stop();

  const unknown = start();
  unknown.send({ type: 'SEARCH', query: '', limit: 1 });
  await settled(unknown, 'selecting');
  unknown.send({ type: 'SELECT', operationId: 'not_a_real_operation' });
  await settled(unknown, 'failed');
  assert.equal(unknown.getSnapshot().context.error, 'operation_rejected');
  const beforeRestart = stats.started;
  unknown.send({ type: 'RESTART' });
  assert.equal(unknown.getSnapshot().value, 'idle');
  assert.equal(stats.started, beforeRestart);
  unknown.stop();

  const nested = start();
  nested.send({ type: 'SEARCH', query: '', limit: 1 });
  await settled(nested, 'selecting');
  nested.send({ type: 'SELECT', operationId: 'tiktok_profile' });
  await settled(nested, 'ready');
  nested.send({ type: 'PREVIEW', parameters: { unknown_parameter: 'synthetic' } });
  await settled(nested, 'failed');
  assert.equal(nested.getSnapshot().context.error, 'preview_rejected');
  nested.stop();
  assert.equal(stats.started, 8);
  assert.equal(stats.closed, 8);
  assert.deepEqual(stats.childGuardCounts, Array(8).fill(0));
  assert.equal(parentSocketAttempts, 0);
  console.log('XSTATE_VALIDATION=' + JSON.stringify({
    histories, preview, stats, parentSocketAttempts,
    catalogTotal: 197, actualActors: 3, earlyPreviewRejected: true,
    invalidSearchSelectionAndPreviewGuarded: true,
    unknownOperationFailed: true, nestedParametersFailed: true,
    restartDoesNotInvokeTool: true, executeTransitionAvailable: false,
    modelCalls: 0, providerCalls: 0, paidCalls: 0,
  }));
});
