// MIT. Vue Composition API with local assets and real loopback planning calls.
import { createApp, ref, computed } from '/vendor/vue.mjs';

createApp({
  setup() {
    const query = ref('');
    const operationId = ref('tiktok_profile');
    const parameters = ref('{"handle":"synthetic_example"}');
    const busy = ref(false);
    const error = ref('');
    const result = ref(null);
    const formatted = computed(() => result.value ? JSON.stringify(result.value, null, 2) : 'Choose a local planning action.');
    async function run(url, options) {
      busy.value = true;
      error.value = '';
      result.value = null;
      try {
        const response = await fetch(url, options);
        result.value = await response.json();
        if (!response.ok) error.value = 'Local planner rejected the input.';
      } catch { error.value = 'Local planner unavailable.'; }
      finally { busy.value = false; }
    }
    const search = () => run('/api/catalog?query=' + encodeURIComponent(query.value));
    const inspect = () => run('/api/operation?operation_id=' + encodeURIComponent(operationId.value));
    function preview() {
      let values;
      try {
        values = JSON.parse(parameters.value);
        if (!values || typeof values !== 'object' || Array.isArray(values)) throw new Error();
      } catch { result.value = null; error.value = 'Enter a valid synthetic JSON object.'; return; }
      return run('/api/preview', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ operation_id: operationId.value, parameters: values }) });
    }
    return { query, operationId, parameters, busy, error, formatted, search, inspect, preview };
  },
}).mount('#app');
