// MIT. One explicit subscription to a synthetic three-step planning batch.
import {lastValueFrom,toArray} from 'rxjs';
import {createPlanner} from './planner.mjs';
if(!process.env.SMS_MCP_ENTRY)throw new Error('Set SMS_MCP_ENTRY to the installed fixed adapter src/cli.js');
const {plan$,stats,pipelineStats}=createPlanner({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard:process.env.SMS_MCP_GUARD});
try{
  const rows=await lastValueFrom(plan$([
    {kind:'search',query:'tiktok'},
    {kind:'inspect',operation_id:'tiktok_profile'},
    {kind:'preview',operation_id:'tiktok_profile',parameters:{handle:'synthetic_example'}},
  ]).pipe(toArray()));
  console.log(JSON.stringify({ok:true,rows,diagnostics:{stats,pipelineStats},provider_data_request_sent:false},null,2));
}catch{
  console.error('Local planning failed; no automatic retry or provider execution.');
  process.exitCode=2;
}
