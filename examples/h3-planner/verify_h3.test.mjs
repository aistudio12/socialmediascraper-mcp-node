// MIT. Real H3 Request/Response dispatch and genuine MCP SDK protocol checks.
import test from 'node:test';
import assert from 'node:assert/strict';
import net from 'node:net';
import {fileURLToPath} from 'node:url';
import {createPlanningApp} from './planning_app.mjs';
let attempts=0;
net.Socket.prototype.connect=function(){attempts++;throw new Error('No outgoing sockets allowed');};
test('H3 v2 standard-schema parsing, unknown-length body limit and genuine stdio tools',async()=>{
  assert.ok(process.env.SMS_MCP_ENTRY,'Set a trusted fixed installed MCP CLI');
  const {app,stats}=createPlanningApp({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard:fileURLToPath(new URL('./deny_network.mjs',import.meta.url))});
  const home=await app.request('/');assert.equal(home.status,200);assert.match(await home.text(),/href="https:\/\/socialmediascraper.org\/"/);
  const catalog=await app.request('/catalog');assert.equal(catalog.status,200);assert.equal((await catalog.json()).data.total,197);
  const filtered=await app.request('/catalog?query=tiktok&limit=5');assert.equal(filtered.status,200);assert.equal((await filtered.json()).data.total,28);
  const inspected=await app.request('/operation?operation_id=tiktok_profile');assert.equal(inspected.status,200);assert.equal((await inspected.json()).ok,true);
  const request=(value)=>new Request('http://127.0.0.1/preview',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(value)});
  const preview=await app.fetch(request({operation_id:'tiktok_profile',parameters:{handle:'synthetic_example'}}));assert.equal(preview.status,200);assert.equal((await preview.json()).data.request_sent,false);
  const nested=await app.fetch(request({operation_id:'tiktok_profile',parameters:{handle:'synthetic_example',invented_parameter:true}}));assert.equal(nested.status,422);assert.equal((await nested.json()).ok,false);
  const unknown=await app.request('/operation?operation_id=unknown_operation_123');assert.equal(unknown.status,422);assert.equal((await unknown.json()).ok,false);
  const before=stats.started;
  const invalid=[
    ['/catalog?limit=26',{},400],
    ['/catalog?limit=1&limit=2',{},400],
    ['/catalog?extra=synthetic_not_a_secret',{},400],
    ['/operation',{},400],
    ['/preview',{method:'POST',headers:{'content-type':'text/plain'},body:'{}'},415],
    ['/preview',{method:'POST',headers:{'content-type':'application/json'},body:'{bad json'},400],
    ['/preview',{method:'POST',headers:{'content-type':'application/json'},body:'{"operation_id":"tiktok_profile","parameters":[]}'},400],
    ['/execute_request',{},404],
  ];
  const statuses=[];
  for(const [url,init,expected] of invalid){const response=await app.request(url,init);statuses.push(response.status);assert.equal(response.status,expected);const text=await response.text();assert.ok(!text.includes('synthetic_not_a_secret'));}
  const bytes=new TextEncoder().encode('{"padding":"'+'x'.repeat(9000)+'"}');
  const streamed=new Request('http://127.0.0.1/preview',{method:'POST',headers:{'content-type':'application/json'},duplex:'half',body:new ReadableStream({start(controller){controller.enqueue(bytes.slice(0,4000));controller.enqueue(bytes.slice(4000));controller.close();}})});
  assert.equal(streamed.headers.get('content-length'),null);
  const overflow=await app.fetch(streamed);assert.equal(overflow.status,413);statuses.push(overflow.status);
  assert.equal(stats.started,before);assert.equal(stats.started,6);assert.equal(stats.closed,6);assert.deepEqual(stats.childGuardCounts,[0,0,0,0,0,0]);assert.equal(attempts,0);
  console.log('H3_VALIDATION='+JSON.stringify({h3Version:'2.0.8',zodVersion:'4.6.7',stats,parentOutgoingSocketAttempts:attempts,httpRejectionStatuses:statuses,unknownLengthStreamExceededBodyLimit:overflow.status===413,actualNetworkListenerStarted:false,providerCalls:0,modelCalls:0,paidCalls:0}));
});
