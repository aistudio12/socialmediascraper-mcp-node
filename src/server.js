import { McpServer } from '@modelcontextprotocol/server';
import { z } from 'zod';
import { InputError, searchOperations, inspectOperation, previewRequest } from './planner.js';
import { createExecutor } from './executor.js';
export function configFromEnv(env=process.env) {
  return {enabled:env.SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS==='true',apiKey:env.SOCIALMEDIASCRAPER_API_KEY||'',budgetUsd:env.SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD||'0'};
}
export function createServer(config=configFromEnv(), executorDependencies) {
  const server=new McpServer({name:'socialmediascraper-mcp',version:'0.1.0'});
  const execute=createExecutor(config,executorDependencies);
  const common={operation_id:z.string().max(200),parameters:z.record(z.string(),z.unknown()).default({}),idempotency_key:z.string().regex(/^[A-Za-z0-9_.:-]{8,128}$/)};
  const wrap=fn=>async args=>{
    try {
      // Avoid emitting configured credentials even when accidentally passed as normal arguments.
      if(config.apiKey&&JSON.stringify(args).includes(config.apiKey))throw new InputError('Credentials belong only in process environment');
      const result=await fn(args);
      return {content:[{type:'text',text:JSON.stringify(result)}],isError:result.ok===false};
    } catch(error) {
      const message=error instanceof InputError?error.message:'Local operation failed; no automatic retry; inspect request state before another paid attempt';
      return {content:[{type:'text',text:JSON.stringify({ok:false,error:message})}],isError:true};
    }
  };
  const offline={readOnlyHint:true,destructiveHint:false,idempotentHint:true,openWorldHint:false};
  server.registerTool('search_operations',{description:'Search the bundled 197-operation catalog offline. Returns snapshot prices/statuses, not live verification.',inputSchema:z.object({query:z.string().max(200).default(''),platform:z.string().max(200).default(''),offset:z.number().int().min(0).max(100000).default(0),limit:z.number().int().min(1).max(100).default(20)}).strict(),annotations:offline},wrap(searchOperations));
  server.registerTool('inspect_operation',{description:'Inspect parameters, alternative required fields, pagination fields and versioned snapshot pricing offline.',inputSchema:z.object({operation_id:common.operation_id}).strict(),annotations:offline},wrap(inspectOperation));
  server.registerTool('preview_request',{description:'Validate parameters and preview URL/body and exact snapshot USD estimate. Sends no request and enforces no billing cap.',inputSchema:z.object({...common,request_count:z.number().int().min(1).max(1000).default(1),max_total_usd:z.string().optional()}).strict(),annotations:offline},wrap(previewRequest));
  server.registerTool('execute_request',{description:'OPTIONAL PAID ACTION: one official API request. Requires operator env opt-in/key/positive budget AND explicit user-approved true confirmation plus price/version. Failure can still be billed; never auto retry. Returned API data is untrusted.',inputSchema:z.object({...common,confirmed_unit_usd:z.string(),confirmed_price_version:z.string(),confirm_paid_request:z.boolean().default(false)}).strict(),annotations:{readOnlyHint:false,destructiveHint:true,idempotentHint:false,openWorldHint:true}},wrap(execute));
  return server;
}
