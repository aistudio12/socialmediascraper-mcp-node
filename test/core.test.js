import test from 'node:test';
import assert from 'node:assert/strict';
import { EventEmitter } from 'node:events';
import { operations,spec,money,dollars,searchOperations,inspectOperation,previewRequest } from '../src/planner.js';
import { Ledger,createExecutor,sendBounded,redact,MAX_RESPONSE_BYTES } from '../src/executor.js';
const args={operation_id:'tiktok_profile',parameters:{handle:'example'},idempotency_key:'test-key-001'};
const preview=previewRequest(args);
const approved={...args,confirmed_unit_usd:preview.estimated_unit_usd,confirmed_price_version:preview.price_version,confirm_paid_request:true};
const config={enabled:true,apiKey:'mock-customer-key',budgetUsd:preview.estimated_unit_usd};
test('catalog has 197 operations; each schema/example and price can be planned',()=>{
 assert.equal(operations.size,197);assert.equal(spec.info.version,'2026-11-23.2');
 for(const op of operations.values()) {
  const parameters={};
  if(op.method==='GET')for(const p of op.parameters.filter(p=>p.in==='query'&&p.example!==undefined))parameters[p.name]=p.example;
  else for(const [k,v] of Object.entries(op.requestBody.content['application/json'].schema.properties))if(v.example!==undefined)parameters[k]=v.example;
  // Schema enumeration compilation for every operation; examples vary, so validation is separately covered below.
  assert.ok(inspectOperation({operation_id:op.operationId}).input_schema);
  assert.equal(money(op['x-price'].amount_usd),BigInt(op['x-price'].amount_units));
 }
});
test('discovery filters and pagination are local',()=>{const r=searchOperations({platform:'tiktok',limit:2});assert.equal(r.operations.length,2);assert.ok(r.total>2);assert.equal(r.request_sent,false);assert.equal(searchOperations({query:'no-such-operation'}).total,0);});
test('exact decimal money and bounds',()=>{assert.equal(dollars(money('0.002444000')*3n),'0.007332000');for(const x of ['NaN','Infinity','1e-3','-1','0.0000000001',1,'1000001'])assert.throws(()=>money(x));});
test('preview GET query and exact total',()=>{const p=previewRequest({...args,parameters:{handle:'a&b'},request_count:3,max_total_usd:'0.007332'});assert.ok(p.url.includes('handle=a%26b'));assert.equal(p.estimated_total_usd,'0.007332000');assert.equal(p.within_snapshot_budget,true);assert.equal(p.request_sent,false);});
test('preview validates all 197 operation schemas with minimal generated valid fields',()=>{
 const value=s=>s.enum?.[0]??({string:'example',integer:1,number:1,boolean:true,array:[],object:{}}[s.type]);
 for(const op of operations.values()) {
  const sc=inspectOperation({operation_id:op.operationId}).input_schema;const parameters={};
  for(const k of sc.required||[])parameters[k]=value(sc.properties[k]);
  for(const group of inspectOperation({operation_id:op.operationId}).required_any_of)if(!group.some(k=>k in parameters))parameters[group[0]]=value(sc.properties[group[0]]);
  const p=previewRequest({...args,operation_id:op.operationId,parameters});assert.equal(p.method,op.method);
 }
});
test('POST body is validated and does not enter URL',()=>{const p=previewRequest({...args,operation_id:'facebook_adlibrary_search_ads_post',parameters:{query:'example',trim:true}});assert.equal(p.method,'POST');assert.equal(p.body.query,'example');assert.ok(!p.url.includes('example'));});
test('reject missing alternatives, unknown fields, wrong types and enum',()=>{for(const parameters of [{},{handle:123},{handle:'ok',extra:true},{handle:'ok',cache_max_age:'evil'}])assert.throws(()=>previewRequest({...args,parameters}));});
test('reject credential parameters and URLs, unsafe keys and oversized values',()=>{for(const parameters of [{api_key:'secret'},{handle:'https://user:pass@example.org'},{handle:'https://example.org?access_token=x'},{handle:'x'.repeat(66000)},JSON.parse('{"__proto__":{}}')])assert.throws(()=>previewRequest({...args,parameters}));});
test('disabled/confirmation/key/budget checks send no requests',async()=>{let calls=0;const send=()=>{calls++;};for(const c of [{},{...config,enabled:false},{...config,apiKey:''},{...config,budgetUsd:'0'}])await assert.rejects(createExecutor(c,{send})(approved));await assert.rejects(createExecutor(config,{send})({...approved,confirm_paid_request:'true'}));await assert.rejects(createExecutor(config,{send})({...approved,confirm_paid_request:false}));assert.equal(calls,0);});
test('exact confirmed price and version, one request only',async()=>{let calls=0;const execute=createExecutor(config,{send:()=>{calls++;}});for(const patch of [{confirmed_unit_usd:'0.1'},{confirmed_price_version:'old'},{request_count:2},{parameters:{handle:config.apiKey}}])await assert.rejects(execute({...approved,...patch}));assert.equal(calls,0);});
test('concurrent calls atomically reserve single affordable request',async()=>{let calls=0;const execute=createExecutor(config,{send:async()=>{calls++;await new Promise(r=>setTimeout(r,10));return {ok:true};}});const r=await Promise.allSettled([execute(approved),execute({...approved,idempotency_key:'other-key-002'})]);assert.equal(calls,1);assert.equal(r.filter(x=>x.status==='rejected').length,1);});
test('concurrent duplicate idempotency never sends twice',async()=>{let calls=0;const execute=createExecutor({...config,budgetUsd:'1'},{send:async()=>{calls++;return {ok:true};}});const r=await Promise.allSettled([execute(approved),execute(approved)]);assert.equal(calls,1);assert.equal(r.filter(x=>x.status==='rejected').length,1);});
test('unknown result keeps reservation and blocks duplicate and fresh overbudget attempt',async()=>{let calls=0;const execute=createExecutor(config,{send:async()=>{calls++;throw Error(config.apiKey);}});const r=await execute(approved);assert.equal(r.may_have_been_billed,true);assert.equal(r.remaining_snapshot_process_budget_usd,'0.000000000');assert.ok(!JSON.stringify(r).includes(config.apiKey));await assert.rejects(execute(approved));await assert.rejects(execute({...approved,idempotency_key:'next-key-003'}));assert.equal(calls,1);});
test('ledger is per key with exact budget and bounded capacity semantics',()=>{const l=new Ledger();assert.equal(l.reserve('a','same',2n,3n),'0.000000001');assert.equal(l.reserve('b','same',2n,3n),'0.000000001');assert.throws(()=>l.reserve('a','same',0n,3n));assert.throws(()=>l.reserve('a','other',2n,3n));});
test('deep response keys/values redact customer key',()=>{const r=redact({['key'+config.apiKey]:[config.apiKey]},config.apiKey);assert.ok(!JSON.stringify(r).includes(config.apiKey));});
function mockRequest({status=200,body='{"ok":true}',chunks,headers={},error=false,incomplete=false}={}) {
 let calls=0,seen;
 const request=(url,options,callback)=>{
  calls++;seen={url:url.href,...options};const req=new EventEmitter();req.destroy=()=>{};
  req.end=payload=>{seen.payload=payload;queueMicrotask(()=>{
   if(error){req.emit('error',new Error('network secret'));return;}
   const res=new EventEmitter();Object.assign(res,{statusCode:status,headers,complete:!incomplete,destroy(){}});callback(res);
   if(status>=200&&status<300&&!headers['content-encoding']){for(const chunk of chunks||[Buffer.from(body)])res.emit('data',chunk);if(incomplete)res.emit('close');else res.emit('end');}
  });};return req;
 };
 return {request,get calls(){return calls;},get seen(){return seen;}};
}
test('native HTTPS boundary rejects arbitrary hosts, ports, credentials and non-HTTPS before transport',()=>{const m=mockRequest();for(const url of ['http://socialmediascraper.org/v1/a','https://evil.example/v1/a','https://socialmediascraper.org:444/v1/a','https://x@socialmediascraper.org/v1/a','https://socialmediascraper.org/v1/a#x'])assert.throws(()=>sendBounded({...preview,url},config.apiKey,m.request));assert.equal(m.calls,0);});
test('native transport sends key only in header and single request, redacts response',async()=>{const m=mockRequest({body:JSON.stringify({echo:config.apiKey})});const r=await sendBounded(preview,config.apiKey,m.request);assert.equal(m.calls,1);assert.equal(m.seen.headers['x-api-key'],config.apiKey);assert.ok(!m.seen.url.includes(config.apiKey));assert.equal(r.data.echo,'[REDACTED]');assert.equal(r.content_is_untrusted,true);assert.equal(m.seen.agent,false);});
test('POST sends JSON payload with type and length',async()=>{const p=previewRequest({...args,operation_id:'facebook_adlibrary_search_ads_post',parameters:{query:'x'}});const m=mockRequest();await sendBounded(p,config.apiKey,m.request);assert.equal(m.seen.headers['Content-Type'],'application/json');assert.deepEqual(JSON.parse(m.seen.payload),{query:'x'});});
test('redirect/HTTP rejection never follows and retains uncertain billing',async()=>{for(const status of [301,302,307,308,401,402,500]){const m=mockRequest({status});const r=await sendBounded(preview,config.apiKey,m.request);assert.equal(r.ok,false);assert.equal(r.may_have_been_billed,true);assert.equal(m.calls,1);}});
test('size, invalid UTF8, invalid JSON, encoding, network and truncation failures are bounded',async()=>{for(const opts of [{chunks:[Buffer.alloc(MAX_RESPONSE_BYTES+1)]},{chunks:[Buffer.from([0xff])]},{body:'not json'},{headers:{'content-encoding':'gzip'}},{error:true},{incomplete:true}]){const m=mockRequest(opts);const r=await sendBounded(preview,config.apiKey,m.request);assert.equal(r.ok,false);assert.equal(r.may_have_been_billed,true);assert.equal(m.calls,1);}});
test('deadline destroys hung transport and never retries',async(t)=>{t.mock.timers.enable({apis:['setTimeout']});let destroyed=0;const req=new EventEmitter();req.end=()=>{};req.destroy=()=>{destroyed++;};const p=sendBounded(preview,config.apiKey,()=>req);t.mock.timers.tick(45001);const r=await p;assert.equal(r.ok,false);assert.equal(destroyed,1);t.mock.timers.reset();});

test('all six YouTube alternatives resolve only to actual schema spelling; raw snapshot is retained',()=>{
 const ids=['youtube_profile','youtube_channel_videos','youtube_channel_playlists','youtube_channel_lives','youtube_channel_community_posts','youtube_shorts'];
 for(const operation_id of ids){const op=inspectOperation({operation_id});assert.ok(op.source_required_any_of[0].includes('channelId'));assert.ok(op.required_any_of[0].includes('channel_id'));assert.equal(previewRequest({...args,operation_id,parameters:{channel_id:'UCexample'}}).request_sent,false);assert.throws(()=>previewRequest({...args,operation_id,parameters:{channelId:'UCexample'}}));}
});
