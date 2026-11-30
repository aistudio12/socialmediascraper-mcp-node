// MIT. Real RxJS subscriptions and actual MCP protocol, no mock client.
import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {lastValueFrom,toArray,materialize,take,tap} from 'rxjs';
import {createPlanner} from './planner.mjs';
const base=path.dirname(fileURLToPath(import.meta.url));
if(!process.env.SMS_MCP_ENTRY)throw new Error('Set SMS_MCP_ENTRY');
const {plan$,stats,pipelineStats}=createPlanner({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard:path.join(base,'deny_network.mjs')});
const batch=[{kind:'search',query:''},{kind:'inspect',operation_id:'tiktok_profile'},{kind:'preview',operation_id:'tiktok_profile',parameters:{handle:'synthetic_example'}}];
const cold=plan$(batch);
assert.equal(stats.started,0);
batch[0].query='mutated_after_creation';
const rows=await lastValueFrom(cold.pipe(tap(()=>assert.equal(stats.started,stats.closed)),toArray()));
assert.equal(rows[0].result.total,197);assert.equal(rows[2].result.request_sent,false);
assert.deepEqual(rows.map(r=>r.step),[1,2,3]);
assert.equal(stats.started,3);assert.equal(stats.closed,3);assert.equal(pipelineStats.maxParallel,1);
// A zero-consumption subscription never touches the source or starts an MCP process.
assert.deepEqual(await lastValueFrom(plan$([{kind:'inspect',operation_id:'tiktok_profile'}]).pipe(take(0),toArray())),[]);
assert.equal(stats.started,3);
for(const input of [[],Array.from({length:9},()=>({kind:'search',query:''})),[{kind:'execute',operation_id:'tiktok_profile'}],[{kind:'search',query:''},{kind:'preview',operation_id:'tiktok_profile',parameters:[]}],[{kind:'preview',operation_id:'tiktok_profile',parameters:{x:Infinity}}],[{kind:'search',query:'',extra:()=>{}}]]){
  const notices=await lastValueFrom(plan$(input).pipe(materialize(),toArray()));
  assert.deepEqual(notices.map(n=>n.kind),['E']);assert.equal(notices[0].error.code,'invalid_batch');
}
assert.equal(stats.started,3);
const failure=await lastValueFrom(plan$([{kind:'search',query:'tiktok'},{kind:'preview',operation_id:'tiktok_profile',parameters:{handle:'synthetic_example',invented_parameter:true}},{kind:'inspect',operation_id:'tiktok_profile'}]).pipe(materialize(),toArray()));
assert.deepEqual(failure.map(n=>n.kind),['N','E']);assert.equal(failure[0].value.result.total,28);assert.equal(failure[1].error.code,'operation_rejected');
assert.equal(stats.started,5);assert.equal(stats.closed,5);assert.equal(pipelineStats.active,0);
const unknown=await lastValueFrom(plan$([{kind:'inspect',operation_id:'unknown_operation_123'}]).pipe(materialize(),toArray()));
assert.deepEqual(unknown.map(n=>n.kind),['E']);assert.equal(unknown[0].error.code,'operation_rejected');
assert.equal(stats.started,6);assert.equal(stats.closed,6);assert.equal(pipelineStats.attempted,6);assert.equal(pipelineStats.completed,4);
assert.equal(stats.childGuardCounts.length,6);assert.ok(stats.childGuardCounts.every(x=>x===0));
console.log(JSON.stringify({coldBeforeSubscription:true,inputSnapshotPassed:true,zeroConsumptionNoProcess:true,invalidBatchesRejectedBeforeProcess:6,eachSuccessAfterContextClose:true,errorStopsQueuedStep:true,unknownOperationRealError:true,stats,pipelineStats,providerCalls:0,modelCalls:0,paidCalls:0}));
