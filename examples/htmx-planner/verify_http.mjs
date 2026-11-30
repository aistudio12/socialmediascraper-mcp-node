// MIT. Real loopback HTTP checks; genuine local MCP, no mocked tool results.
import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {startServer,fragment} from './server.mjs';
const base=path.dirname(fileURLToPath(import.meta.url));
if(!process.env.SMS_MCP_ENTRY)throw new Error('Set SMS_MCP_ENTRY');
const {server,stats}=await startServer({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard:path.join(base,'deny_network.mjs'),port:0});
const origin=`http://127.0.0.1:${server.address().port}`;
let requests=0;
async function get(route,status=200){requests++;const r=await fetch(origin+route);assert.equal(r.status,status);return r.text();}
async function post(value,status=200,type='application/x-www-form-urlencoded'){
  requests++;const r=await fetch(origin+'/fragment/preview',{method:'POST',headers:{'content-type':type},body:value});assert.equal(r.status,status);return r.text();
}
try{
  assert.match(await get('/'),/href="https:\/\/socialmediascraper.org\/"/);
  const classic=await get('/vendor/htmx.js');
  assert.ok(classic.includes('2.0.11')&&!classic.includes('export default'));
  assert.match(await get('/fragment/catalog'),/&quot;total&quot;: 197/);
  assert.match(await get('/fragment/catalog?query=tiktok'),/&quot;total&quot;: 28/);
  assert.match(await get('/fragment/operation?operation_id=tiktok_profile'),/data-ok="true"/);
  const form=parameters=>new URLSearchParams({operation_id:'tiktok_profile',parameters:JSON.stringify(parameters)});
  assert.match(await post(form({handle:'synthetic_example'})),/&quot;request_sent&quot;: false/);
  assert.match(await post(form({handle:'synthetic_example',invented_parameter:true}),422),/data-ok="false"/);
  assert.match(await get('/fragment/operation?operation_id=unknown_operation_123',422),/data-ok="false"/);
  assert.equal(stats.started,6);assert.equal(stats.closed,6);
  for(const route of ['/fragment/catalog?query=a&query=b','/fragment/catalog?extra=x','/fragment/operation','/execute_request']){
    assert.match(await get(route,route==='/execute_request'?404:400),/data-ok="false"/);
  }
  assert.match(await post(new URLSearchParams({operation_id:'tiktok_profile',parameters:'{bad json'}),400),/data-ok="false"/);
  assert.match(await post(form([]),400),/data-ok="false"/);
  assert.match(await post('operation_id=tiktok_profile&parameters=%7B%22x%22%3A1e999%7D',400),/data-ok="false"/);
  assert.match(await post(new URLSearchParams({operation_id:'tiktok_profile',parameters:'{}',extra:'secret_probe_not_echoed'}),400),/data-ok="false"/);
  assert.match(await post('{}',415,'application/json'),/data-ok="false"/);
  assert.match(await post('x'.repeat(8193),413),/data-ok="false"/);
  assert.equal(stats.started,6);assert.equal(stats.closed,6);
  assert.equal(stats.childGuardCounts.length,6);assert.ok(stats.childGuardCounts.every(n=>n===0));
  const escaped=fragment({ok:true,data:'<img src=x onerror=alert(1)>'});
  assert.ok(escaped.includes('&lt;img'));assert.ok(!escaped.includes('<img'));
  console.log(JSON.stringify({actualLoopbackHttp:true,requests,stats,htmlEscapingProbePassed:true,providerCalls:0,modelCalls:0,paidCalls:0}));
}finally{
  await new Promise(resolve=>{server.close(resolve);server.closeAllConnections();});
}
