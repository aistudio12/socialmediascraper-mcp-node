// MIT. H3 v2 native validation/response APIs over genuine local MCP planning.
import {H3,getValidatedQuery,readValidatedBody,assertBodySize} from 'h3';
import * as z from 'zod';
import {createLocalTools} from './local_mcp.mjs';
const Catalog=z.strictObject({query:z.string().max(200).default(''),limit:z.string().regex(/^([1-9]|1[0-9]|2[0-5])$/).default('5').transform(Number)});
const Operation=z.strictObject({operation_id:z.string().min(1).max(100)});
const Preview=z.strictObject({operation_id:z.string().min(1).max(100),parameters:z.record(z.string(),z.json())});
function guarded(handler){
  return async(event)=>{
    try{return await handler(event);}catch(error){
      const code=error.status??error.statusCode;
      return Response.json({ok:false,error:'Local input or planning failure; input not echoed; no automatic retry',provider_data_request_sent:false},{status:[400,404,413,415,422].includes(code)?code:500});
    }
  };
}
export function createPlanningApp(options){
  const {invoke,stats}=createLocalTools(options);
  const app=new H3({debug:false,silent:true});
  app.get('/',()=>new Response('<!doctype html><html lang="en"><meta charset="utf-8"><title>SocialMediaScraper H3 planner</title><h1>Local H3 request-planning example</h1><p><a href="https://socialmediascraper.org/">socialmediascraper.org</a> · <a href="https://socialmediascraper.org/docs/">API documentation</a> · <a href="https://socialmediascraper.org/pricing/">Current pricing</a></p><p>Free local planning; real API data requires customer credentials and prepaid credits. This source example has no public listener.</p></html>',{headers:{'content-type':'text/html; charset=utf-8'}}));
  const result=async(name,args)=>{const value=await invoke(name,args);return Response.json(value,{status:value.ok?200:422});};
  app.get('/catalog',guarded(async(event)=>result('search_operations',await getValidatedQuery(event,Catalog))));
  app.get('/operation',guarded(async(event)=>result('inspect_operation',await getValidatedQuery(event,Operation))));
  app.post('/preview',guarded(async(event)=>{
    if(event.req.headers.get('content-type')?.split(';')[0].trim().toLowerCase()!=='application/json')return Response.json({ok:false,error:'Use application/json',provider_data_request_sent:false},{status:415});
    await assertBodySize(event,8192);
    const value=await readValidatedBody(event,Preview);
    return result('preview_request',{...value,idempotency_key:'h3-synthetic-preview-001'});
  }));
  return {app,stats};
}
