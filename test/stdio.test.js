import test from 'node:test';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/client';
import { StdioClientTransport } from '@modelcontextprotocol/client/stdio';
const cli=process.env.MCP_PACKED_CLI || fileURLToPath(new URL('../src/cli.js',import.meta.url));
const mock=fileURLToPath(new URL('./mock-https.js',import.meta.url));
async function connected(env,fn) {
 const transport=new StdioClientTransport({command:process.execPath,args:['--import',mock,cli],env,stderr:'pipe'});
 let stderr='';transport.stderr.on('data',d=>{stderr+=d;});
 const client=new Client({name:'socialmediascraper-offline-test',version:'0.1.0'});
 try{await client.connect(transport);await fn(client);assert.ok(!stderr.includes('mock-secret-customer-key'));}
 finally{await client.close();}
}
const unpack=r=>JSON.parse(r.content.find(c=>c.type==='text').text);
test('real SDK initializes stdio, lists exactly four tools and calls discovery/inspect/preview/disabled execution', {timeout:15000},async()=>{
 await connected({SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS:'false'},async client=>{
  const tools=await client.listTools();assert.deepEqual(tools.tools.map(t=>t.name).sort(),['execute_request','inspect_operation','preview_request','search_operations']);
  const discovery=unpack(await client.callTool({name:'search_operations',arguments:{limit:1}}));assert.equal(discovery.total,197);assert.equal(discovery.request_sent,false);
  const inspect=unpack(await client.callTool({name:'inspect_operation',arguments:{operation_id:'tiktok_profile'}}));assert.ok(inspect.input_schema.properties.handle);
  const p=unpack(await client.callTool({name:'preview_request',arguments:{operation_id:'tiktok_profile',parameters:{handle:'example'},idempotency_key:'stdio-preview-001'}}));assert.equal(p.request_sent,false);
  const result=await client.callTool({name:'execute_request',arguments:{operation_id:'tiktok_profile',parameters:{handle:'example'},idempotency_key:'stdio-execute-001',confirmed_unit_usd:p.estimated_unit_usd,confirmed_price_version:p.price_version,confirm_paid_request:true}});assert.equal(result.isError,true);assert.match(unpack(result).error,/disabled/);
 });
});
test('real SDK stdio executes via test-only HTTPS mock, redacts key and blocks repeated attempt', {timeout:15000},async()=>{
 await connected({SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS:'true',SOCIALMEDIASCRAPER_API_KEY:'mock-secret-customer-key',SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD:'0.002444'},async client=>{
  const args={operation_id:'tiktok_profile',parameters:{handle:'example'},idempotency_key:'stdio-paid-001',confirmed_unit_usd:'0.002444',confirmed_price_version:'2026-11-23.retail-1',confirm_paid_request:true};
  const r=unpack(await client.callTool({name:'execute_request',arguments:args}));assert.equal(r.ok,true);assert.equal(r.data.mock,true);assert.equal(r.data.authorization_echo,'[REDACTED]');assert.equal(r.remaining_snapshot_process_budget_usd,'0.000000000');
  const duplicate=await client.callTool({name:'execute_request',arguments:args});assert.equal(duplicate.isError,true);assert.match(unpack(duplicate).error,/already attempted/);
  const missing=await client.callTool({name:'execute_request',arguments:{...args,idempotency_key:'stdio-no-confirm-001',confirm_paid_request:false}});assert.equal(missing.isError,true);
 });
});
