// MIT. Cold, bounded, serial RxJS planning over actual local MCP calls.
import {defer,from,concatMap} from 'rxjs';
import {createLocalTools} from './local_mcp.mjs';

export class PlanningError extends Error{
  constructor(code){super('Local planning rejected; no automatic retry');this.name='PlanningError';this.code=code;}
}
function reject(){throw new PlanningError('invalid_batch');}
function finite(value){
  if(value===null||typeof value==='string'||typeof value==='boolean')return;
  if(typeof value==='number'&&!Number.isFinite(value))reject();
  if(typeof value==='number')return;
  if(typeof value!=='object'||(!Array.isArray(value)&&![Object.prototype,null].includes(Object.getPrototypeOf(value))))reject();
  if(value&&typeof value==='object')for(const v of Object.values(value))finite(v);
}
function validate(batch){
  if(!Array.isArray(batch)||batch.length<1||batch.length>8)reject();
  return batch.map(step=>{
    if(!step||typeof step!=='object'||Array.isArray(step))reject();
    const keys=Object.keys(step);
    if(step.kind==='search'){
      if(keys.some(k=>!['kind','query'].includes(k))||typeof step.query!=='string'||step.query.length>200)reject();
      return {tool:'search_operations',arguments:{query:step.query,limit:5}};
    }
    if(typeof step.operation_id!=='string'||step.operation_id.length<1||step.operation_id.length>100)reject();
    if(step.kind==='inspect'){
      if(keys.some(k=>!['kind','operation_id'].includes(k)))reject();
      return {tool:'inspect_operation',arguments:{operation_id:step.operation_id}};
    }
    if(step.kind==='preview'){
      if(keys.some(k=>!['kind','operation_id','parameters'].includes(k))||!step.parameters||typeof step.parameters!=='object'||Array.isArray(step.parameters))reject();
      finite(step.parameters);
      return {tool:'preview_request',arguments:{operation_id:step.operation_id,parameters:step.parameters,idempotency_key:'rxjs-synthetic-preview-001'}};
    }
    reject();
  });
}
export function createPlanner(options){
  const {invoke,stats}=createLocalTools(options);
  const pipelineStats={active:0,maxParallel:0,attempted:0,completed:0};
  function plan$(input){
    // JSON-shaped input is snapshotted before subscription, not read from env or URLs.
    let snapshot;
    try{
      finite(input);
      const encoded=JSON.stringify(input);
      if(typeof encoded!=='string'||Buffer.byteLength(encoded)>8192)reject();
      snapshot=JSON.parse(encoded);
    }catch{return defer(()=>{throw new PlanningError('invalid_batch');});}
    return defer(()=>from(validate(snapshot))).pipe(concatMap((step,index)=>defer(async()=>{
      pipelineStats.active++;pipelineStats.attempted++;
      pipelineStats.maxParallel=Math.max(pipelineStats.maxParallel,pipelineStats.active);
      try{
        const result=await invoke(step.tool,step.arguments);
        // invoke closes its real stdio context before this Promise resolves/rejects.
        if(!result.ok)throw new PlanningError('operation_rejected');
        pipelineStats.completed++;
        return {step:index+1,tool:step.tool,provider_data_request_sent:false,result:result.data};
      }finally{pipelineStats.active--;}
    })));
  }
  return {plan$,stats,pipelineStats};
}
