import assert from 'node:assert/strict';
import { Client } from '@modelcontextprotocol/client';
import { StdioClientTransport } from '@modelcontextprotocol/client/stdio';
const image=process.argv[2];
assert.ok(image,'An explicit built image or digest is required');
let checks=0;
const check=(value,message)=>{assert.ok(value,message);checks++;};
const unpack=r=>JSON.parse(r.content.find(c=>c.type==='text').text);
async function run(extra,verify) {
  const transport=new StdioClientTransport({command:'docker',args:['run','--rm','-i','--network=none','--read-only','--cap-drop=ALL','--security-opt=no-new-privileges',...extra,image],stderr:'pipe'});
  let errors='';transport.stderr.on('data',b=>{errors+=b;});
  const client=new Client({name:'socialmediascraper-container-offline-check',version:'0.1.0'});
  try{await client.connect(transport);await verify(client);check(!errors.includes('synthetic-not-a-provider-key'),'No synthetic environment credential echoed');}
  finally{await client.close();}
}
await run([],async client=>{
  const t=await client.listTools();
  assert.deepEqual(t.tools.map(t=>t.name).sort(),['execute_request','inspect_operation','preview_request','search_operations']);checks++;
  const d=unpack(await client.callTool({name:'search_operations',arguments:{limit:1}}));
  check(d.total===197,'197-operation dated catalog');check(d.request_sent===false,'Discovery is offline');
  const s=unpack(await client.callTool({name:'inspect_operation',arguments:{operation_id:'tiktok_profile'}}));
  check(Boolean(s.input_schema.properties.handle),'Actual operation input schema');
  const args={operation_id:'tiktok_profile',parameters:{handle:'synthetic_handle'},idempotency_key:'container-synthetic-001'};
  const p=unpack(await client.callTool({name:'preview_request',arguments:args}));
  check(p.request_sent===false,'Plan does not send');
  const blocked=await client.callTool({name:'execute_request',arguments:{...args,confirmed_unit_usd:p.estimated_unit_usd,confirmed_price_version:p.price_version,confirm_paid_request:true}});
  check(blocked.isError===true&&/disabled/i.test(unpack(blocked).error),'Execution disabled despite confirmation');
  const invalid=await client.callTool({name:'preview_request',arguments:{...args,parameters:{handle:'synthetic_handle',unknown_field:true}}});
  check(invalid.isError===true,'Unexpected input rejected');
  const unknown=await client.callTool({name:'inspect_operation',arguments:{operation_id:'synthetic_nonexistent_operation'}});
  check(unknown.isError===true,'Unknown operation rejected');
});
await run(['-e','SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS=true','-e','SOCIALMEDIASCRAPER_API_KEY=synthetic-not-a-provider-key','-e','SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD=1'],async client=>{
  const args={operation_id:'tiktok_profile',parameters:{handle:'synthetic_handle'},idempotency_key:'container-synthetic-002'};
  const p=unpack(await client.callTool({name:'preview_request',arguments:args}));
  const r=await client.callTool({name:'execute_request',arguments:{...args,confirmed_unit_usd:p.estimated_unit_usd,confirmed_price_version:p.price_version,confirm_paid_request:true}});
  check(r.isError===true&&/disabled/i.test(unpack(r).error),'Environment cannot enable paid execution in fixed entrypoint');
});
console.log(JSON.stringify({marker:'CONTAINER_STDIO_CHECKS_OK',checks,image,externalNetwork:'disabled for both tested containers',realProviderKeysUsed:0,paidCalls:0}));
