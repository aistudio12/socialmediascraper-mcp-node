// MIT. Genuine SDK protocol checks plus local envelope rejection and CLI checks.
import test from 'node:test';
import assert from 'node:assert/strict';
import net from 'node:net';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {createValidatedPlanner,PlanningCommand} from './planning_schema.mjs';
const base=path.dirname(fileURLToPath(import.meta.url));
let attempts=0;
net.Socket.prototype.connect=function(){attempts++;throw new Error('No outgoing sockets allowed');};

test('strict Zod planning envelope, real MCP sessions, and actual stdin CLI',async()=>{
  assert.ok(process.env.SMS_MCP_ENTRY,'Set fixed installed adapter CLI');
  const guard=path.join(base,'deny_network.mjs');
  const {run,stats}=createValidatedPlanner({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard});
  const invalid=[
    {tool:'execute_request',arguments:{}},
    {tool:'search_operations',arguments:{},api_key:'synthetic_not_a_secret'},
    {tool:'search_operations',arguments:{limit:'5'}},
    {tool:'search_operations',arguments:{limit:26}},
    {tool:'search_operations',arguments:{query:'x'.repeat(201)}},
    {tool:'inspect_operation',arguments:{operation_id:''}},
    {tool:'inspect_operation',arguments:{operation_id:'tiktok_profile',unexpected:true}},
    {tool:'preview_request',arguments:{operation_id:'tiktok_profile',parameters:[]}},
    {tool:'preview_request',arguments:{operation_id:'tiktok_profile',parameters:{x:Infinity}}},
    {tool:'preview_request',arguments:{operation_id:'tiktok_profile',parameters:{x:()=>1}}},
  ];
  for(const value of invalid){const r=await run(value);assert.equal(r.ok,false);assert.equal(r.stage,'envelope');assert.ok(r.issues.length);assert.ok(!JSON.stringify(r).includes('synthetic_not_a_secret'));}
  assert.equal(stats.started,0);
  assert.deepEqual(PlanningCommand.parse({tool:'search_operations',arguments:{}}).arguments,{query:'',limit:5});
  const catalog=await run({tool:'search_operations',arguments:{}});assert.equal(catalog.data.total,197);assert.equal(catalog.stage,'mcp');
  const filtered=await run({tool:'search_operations',arguments:{query:'tiktok',limit:5}});assert.equal(filtered.data.total,28);
  const inspected=await run({tool:'inspect_operation',arguments:{operation_id:'tiktok_profile'}});assert.equal(inspected.ok,true);
  const preview=await run({tool:'preview_request',arguments:{operation_id:'tiktok_profile',parameters:{handle:'synthetic_example'}}});assert.equal(preview.ok,true);assert.equal(preview.data.request_sent,false);
  const nested=await run({tool:'preview_request',arguments:{operation_id:'tiktok_profile',parameters:{handle:'synthetic_example',invented_parameter:true}}});assert.equal(nested.ok,false);assert.equal(nested.stage,'mcp');
  const unknown=await run({tool:'inspect_operation',arguments:{operation_id:'does_not_exist'}});assert.equal(unknown.ok,false);assert.equal(unknown.stage,'mcp');
  assert.equal(stats.started,6);assert.equal(stats.closed,6);assert.deepEqual(stats.childGuardCounts,[0,0,0,0,0,0]);
  const env={PATH:path.dirname(process.execPath)+':/usr/bin:/bin',SMS_MCP_ENTRY:process.env.SMS_MCP_ENTRY,SMS_MCP_GUARD:guard};
  const cli=spawnSync(process.execPath,['--import',guard,path.join(base,'planner_cli.mjs')],{env,input:JSON.stringify({tool:'preview_request',arguments:{operation_id:'tiktok_profile',parameters:{handle:'synthetic_example'}}}),encoding:'utf8',timeout:30000});
  assert.equal(cli.status,0,cli.stderr);const cliResult=JSON.parse(cli.stdout);assert.equal(cliResult.ok,true);assert.equal(cliResult.data.request_sent,false);assert.match(cli.stderr,/offline_network_guard_blocked=0/);
  const badCli=spawnSync(process.execPath,['--import',guard,path.join(base,'planner_cli.mjs')],{env,input:'{bad json',encoding:'utf8',timeout:10000});assert.equal(badCli.status,2);assert.ok(!badCli.stderr.includes('{bad json'));
  const overflow=spawnSync(process.execPath,['--import',guard,path.join(base,'planner_cli.mjs')],{env,input:'x'.repeat(8193),encoding:'utf8',timeout:10000});assert.equal(overflow.status,2);
  assert.equal(attempts,0);
  console.log('ZOD_VALIDATION='+JSON.stringify({zodVersion:'4.6.7',libraryStats:stats,localEnvelopeRejections:invalid.length,libraryParentOutgoingAttempts:attempts,cliPreviewExit:cli.status,cliPreviewRequestSent:cliResult.data.request_sent,cliParentGuardZero:true,cliChildGuardCounterNotExposed:true,malformedCliExit:badCli.status,oversizeCliExit:overflow.status,providerCalls:0,modelCalls:0,paidCalls:0}));
});
