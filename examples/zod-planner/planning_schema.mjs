// MIT. Zod validates the three-tool planning envelope before any MCP process.
import * as z from 'zod';
import {createLocalTools} from './local_mcp.mjs';
const operation=z.string().min(1).max(100);
export const PlanningCommand=z.discriminatedUnion('tool',[
  z.strictObject({tool:z.literal('search_operations'),arguments:z.strictObject({query:z.string().max(200).default(''),limit:z.number().int().min(1).max(25).default(5)})}),
  z.strictObject({tool:z.literal('inspect_operation'),arguments:z.strictObject({operation_id:operation})}),
  z.strictObject({tool:z.literal('preview_request'),arguments:z.strictObject({operation_id:operation,parameters:z.record(z.string(),z.json())})}),
]);
export function createValidatedPlanner(options){
  const {invoke,stats}=createLocalTools(options);
  async function run(value){
    const checked=PlanningCommand.safeParse(value);
    if(!checked.success)return {ok:false,stage:'envelope',issues:checked.error.issues.map(({code,path})=>({code,path})),provider_data_request_sent:false};
    const {tool,arguments:args}=checked.data;
    const result=await invoke(tool,tool==='preview_request'?{...args,idempotency_key:'zod-synthetic-preview-001'}:args);
    return {...result,stage:'mcp'};
  }
  return {run,stats};
}
