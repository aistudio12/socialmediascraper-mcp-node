// MIT. XState v5 state order and Promise actors, with actual offline MCP calls.
import { setup, fromPromise, assign } from 'xstate';
import { createLocalTools } from './local_mcp.mjs';

const freshContext = () => ({ query: '', limit: 5, operationId: '', parameters: {}, catalog: null, operation: null, preview: null, error: null });
const validParameters = value => {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return false;
  try {
    const encoded = JSON.stringify(value, (_, entry) => {
      if (typeof entry === 'number' && !Number.isFinite(entry)) throw new TypeError('Nonfinite parameter');
      if (['undefined', 'function', 'symbol'].includes(typeof entry)) throw new TypeError('Non-JSON parameter');
      return entry;
    });
    return Buffer.byteLength(encoded) <= 8192;
  } catch { return false; }
};

export function createPlanningMachine(settings) {
  const { invoke, stats } = createLocalTools(settings);
  const machine = setup({
    actors: {
      search: fromPromise(({ input }) => invoke('search_operations', input)),
      inspect: fromPromise(({ input }) => invoke('inspect_operation', { operation_id: input.operationId })),
      preview: fromPromise(({ input }) => invoke('preview_request', {
        operation_id: input.operationId, parameters: input.parameters,
        idempotency_key: 'xstate-synthetic-preview-001',
      })),
    },
    guards: {
      validSearch: ({ event }) => typeof event.query === 'string' && event.query.length <= 200 && Number.isInteger(event.limit) && event.limit >= 1 && event.limit <= 25,
      validSelection: ({ event }) => typeof event.operationId === 'string' && event.operationId.length >= 1 && event.operationId.length <= 100,
      validPreview: ({ event }) => validParameters(event.parameters),
      toolSucceeded: ({ event }) => event.output.ok === true,
    },
  }).createMachine({
    id: 'offlinePlanning', initial: 'idle', context: freshContext,
    states: {
      idle: { on: { SEARCH: { guard: 'validSearch', target: 'searching', actions: assign({ query: ({ event }) => event.query, limit: ({ event }) => event.limit }) } } },
      searching: { invoke: {
        src: 'search', input: ({ context }) => ({ query: context.query, limit: context.limit }),
        onDone: [
          { guard: 'toolSucceeded', target: 'selecting', actions: assign({ catalog: ({ event }) => event.output }) },
          { target: 'failed', actions: assign({ error: 'catalog_rejected' }) },
        ],
        onError: { target: 'failed', actions: assign({ error: 'local_planner_failed' }) },
      } },
      selecting: { on: { SELECT: { guard: 'validSelection', target: 'inspecting', actions: assign({ operationId: ({ event }) => event.operationId }) } } },
      inspecting: { invoke: {
        src: 'inspect', input: ({ context }) => ({ operationId: context.operationId }),
        onDone: [
          { guard: 'toolSucceeded', target: 'ready', actions: assign({ operation: ({ event }) => event.output }) },
          { target: 'failed', actions: assign({ error: 'operation_rejected' }) },
        ],
        onError: { target: 'failed', actions: assign({ error: 'local_planner_failed' }) },
      } },
      ready: { on: { PREVIEW: { guard: 'validPreview', target: 'previewing', actions: assign({ parameters: ({ event }) => JSON.parse(JSON.stringify(event.parameters)) }) } } },
      previewing: { invoke: {
        src: 'preview', input: ({ context }) => ({ operationId: context.operationId, parameters: context.parameters }),
        onDone: [
          { guard: 'toolSucceeded', target: 'planned', actions: assign({ preview: ({ event }) => event.output }) },
          { target: 'failed', actions: assign({ error: 'preview_rejected' }) },
        ],
        onError: { target: 'failed', actions: assign({ error: 'local_planner_failed' }) },
      } },
      planned: { on: { RESTART: { target: 'idle', actions: assign(freshContext) } } },
      failed: { on: { RESTART: { target: 'idle', actions: assign(freshContext) } } },
    },
  });
  // No EXECUTE transition, paid actor, automatic retry, persistence or server.
  return { machine, stats };
}
