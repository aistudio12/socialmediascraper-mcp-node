// MIT. htmx lifecycle hooks keep stale plans out of the shared result region.
document.body.addEventListener('htmx:beforeRequest',()=>{
  document.querySelector('#result').replaceChildren();
  document.querySelector('#status').textContent='Planning locally…';
});
document.body.addEventListener('htmx:beforeSwap',event=>{
  if([400,413,415,422].includes(event.detail.xhr.status))event.detail.shouldSwap=true;
});
document.body.addEventListener('htmx:afterRequest',event=>{
  document.querySelector('#status').textContent=`HTTP ${event.detail.xhr.status}; local planning only, no provider request.`;
});
document.body.addEventListener('htmx:sendError',()=>{
  document.querySelector('#result').replaceChildren();
  document.querySelector('#status').textContent='Local connection failed. No automatic retry.';
});
