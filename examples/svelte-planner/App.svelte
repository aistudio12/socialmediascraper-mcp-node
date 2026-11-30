<script>
  let { result = null } = $props();
</script>
<svelte:head><title>SocialMediaScraper Svelte SSR planner</title></svelte:head>
<main>
  <h1>SocialMediaScraper — Svelte SSR planning workbench</h1>
  <p><a href="https://socialmediascraper.org/">socialmediascraper.org</a> · <a href="https://socialmediascraper.org/docs/">API documentation</a> · <a href="https://socialmediascraper.org/pricing/">Current pricing</a></p>
  <p>Free local planning, no model/customer key. Real API data requires your own credentials and prepaid credits. Synthetic inputs only; never paste secrets. No data-execution button.</p>
  <h2>Search local operation metadata</h2>
  <form action="/catalog" method="get">
    <label for="query">Catalog query</label><input id="query" name="query" value="tiktok" maxlength="200" />
    <label for="limit">Result limit</label><input id="limit" name="limit" type="number" min="1" max="25" value="5" />
    <button type="submit">Search catalog</button>
  </form>
  <h2>Inspect an operation</h2>
  <form action="/operation" method="get">
    <label for="inspect_operation">Operation ID</label><input id="inspect_operation" name="operation_id" value="tiktok_profile" maxlength="100" />
    <button type="submit">Inspect operation</button>
  </form>
  <h2>Preview synthetic parameters</h2>
  <form action="/preview" method="post">
    <label for="preview_operation">Operation ID</label><input id="preview_operation" name="operation_id" value="tiktok_profile" maxlength="100" />
    <label for="parameters_json">Synthetic JSON parameters</label><textarea id="parameters_json" name="parameters_json" rows="3">{'{"handle":"synthetic_example"}'}</textarea>
    <button type="submit">Preview only</button>
  </form>
  <h2>Planning result</h2>
  <pre id="result">{result === null ? 'Choose a local planning action.' : JSON.stringify(result, null, 2)}</pre>
</main>
