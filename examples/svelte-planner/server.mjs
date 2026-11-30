// MIT. Real Svelte SSR over plain loopback HTML forms; genuine local MCP.
import { createServer } from 'node:http';
import { render } from 'svelte/server';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import App from './dist/App.mjs';
import { createLocalTools } from './local_mcp.mjs';

export function page(result=null){
  const {head,body}=render(App,{props:{result}});
  return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'+head+'</head><body>'+body+'</body></html>';
}
function inputError(status=400){return Object.assign(new Error('Invalid local input'),{status});}
function id(value){if(typeof value!=='string'||value.length<1||value.length>100)throw inputError();return value;}
function finiteNumbers(value){
  if(typeof value==='number'&&!Number.isFinite(value))throw inputError();
  if(value&&typeof value==='object')for(const item of Object.values(value))finiteNumbers(item);
}
function knownKeys(params,keys){for(const key of params.keys())if(!keys.includes(key)||params.getAll(key).length!==1)throw inputError();}
async function formBody(req){
  if(req.headers['content-type']?.split(';')[0].trim().toLowerCase()!=='application/x-www-form-urlencoded'){req.resume();throw inputError(415);}
  let size=0;let overflow=false;let chunks=[];
  for await(const chunk of req){size+=chunk.length;if(size>16384){overflow=true;chunks=[];}else if(!overflow)chunks.push(chunk);}
  if(overflow)throw inputError(413);
  return new URLSearchParams(Buffer.concat(chunks).toString('utf8'));
}
export async function startServer({node,cli,guard,port=8770}){
  const {invoke,stats}=createLocalTools({node,cli,guard});
  function html(res,result,status=200){
    res.writeHead(status,{'content-type':'text/html; charset=utf-8','content-security-policy':"default-src 'none'; form-action 'self'; base-uri 'none'"});res.end(page(result));
  }
  const server=createServer(async(req,res)=>{
    try{
      const url=new URL(req.url,'http://127.0.0.1');let result;
      if(req.method==='GET'&&url.pathname==='/')return html(res,null);
      if(req.method==='GET'&&url.pathname==='/catalog'){
        knownKeys(url.searchParams,['query','limit']);const query=url.searchParams.get('query')??'';const raw=url.searchParams.get('limit')??'5';
        if(query.length>200||!/^([1-9]|1[0-9]|2[0-5])$/.test(raw))throw inputError();
        result=await invoke('search_operations',{query,limit:Number(raw)});
      }else if(req.method==='GET'&&url.pathname==='/operation'){
        knownKeys(url.searchParams,['operation_id']);result=await invoke('inspect_operation',{operation_id:id(url.searchParams.get('operation_id'))});
      }else if(req.method==='POST'&&url.pathname==='/preview'){
        const form=await formBody(req);knownKeys(form,['operation_id','parameters_json']);const operation=id(form.get('operation_id'));const raw=form.get('parameters_json');
        if(raw===null||Buffer.byteLength(raw)>8192)throw inputError();let parameters;
        try{parameters=JSON.parse(raw);}catch{throw inputError();}
        if(!parameters||typeof parameters!=='object'||Array.isArray(parameters))throw inputError();
        finiteNumbers(parameters);
        result=await invoke('preview_request',{operation_id:operation,parameters,idempotency_key:'svelte-ssr-synthetic-preview-001'});
      }else{req.resume();throw inputError(404);}
      html(res,result,result.ok?200:422);
    }catch(error){
      if(!res.headersSent)html(res,{ok:false,error:'Local input or planning error; submitted input not echoed; no automatic retry',provider_data_request_sent:false},[400,404,413,415].includes(error.status)?error.status:500);
      else res.end();
    }
  });
  await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(port,'127.0.0.1',resolve);});
  return {server,stats};
}
if(process.argv[1]&&fileURLToPath(import.meta.url)===path.resolve(process.argv[1])){
  if(!process.env.SMS_MCP_ENTRY)throw new Error('Set SMS_MCP_ENTRY to the trusted installed adapter CLI');
  const {server}=await startServer({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard:process.env.SMS_MCP_GUARD});
  console.log('Svelte SSR local source example: http://127.0.0.1:8770/');
  process.once('SIGINT',()=>{server.close();server.closeAllConnections();});
}
