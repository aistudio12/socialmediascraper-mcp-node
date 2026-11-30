// MIT. Local HTML fragments, genuine MCP planning, no execution endpoint.
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {createLocalTools} from './local_mcp.mjs';

const base=path.dirname(fileURLToPath(import.meta.url));
const require=createRequire(import.meta.url);
const escape=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const invalid=status=>Object.assign(new Error('Rejected local input'),{status});
function fields(params,allowed){
  if([...params.keys()].some(k=>!allowed.includes(k)||params.getAll(k).length!==1))throw invalid(400);
  return params;
}
function operation(value){if(typeof value!=='string'||value.length<1||value.length>100)throw invalid(400);return value;}
function finite(value){
  if(typeof value==='number'&&!Number.isFinite(value))throw invalid(400);
  if(value&&typeof value==='object')for(const v of Object.values(value))finite(v);
}
async function formBody(req){
  if(req.headers['content-type']?.split(';')[0].trim()!=='application/x-www-form-urlencoded'){req.resume();throw invalid(415);}
  let size=0,overflow=false,chunks=[];
  for await(const chunk of req){size+=chunk.length;if(size>8192){overflow=true;chunks=[];}else if(!overflow)chunks.push(chunk);}
  if(overflow)throw invalid(413);
  return fields(new URLSearchParams(Buffer.concat(chunks).toString('utf8')),['operation_id','parameters']);
}
export function fragment(result){
  return `<section data-ok="${result.ok===true}" aria-label="Planning result"><h2>${result.ok?'Local plan':'Planning rejected'}</h2><pre>${escape(JSON.stringify(result,null,2))}</pre></section>`;
}
export async function startServer({node,cli,guard,port=8773}){
  const {invoke,stats}=createLocalTools({node,cli,guard});
  const html=(res,body,status=200)=>{res.writeHead(status,{'content-type':'text/html; charset=utf-8','cache-control':'no-store','x-content-type-options':'nosniff'});res.end(body);};
  const failure=(res,status)=>html(res,fragment({ok:false,error:'Local input rejected or planning failed; input not echoed',provider_data_request_sent:false}),status);
  const server=createServer(async(req,res)=>{
    try{
      const url=new URL(req.url,'http://127.0.0.1');
      const staticFiles={
        '/':[path.join(base,'index.html'),'text/html; charset=utf-8'],
        '/events.mjs':[path.join(base,'events.mjs'),'text/javascript; charset=utf-8'],
        '/vendor/htmx.js':[path.join(path.dirname(require.resolve('htmx.org')),'htmx.min.js'),'text/javascript; charset=utf-8'],
      };
      if(req.method==='GET'&&staticFiles[url.pathname]){
        const [file,type]=staticFiles[url.pathname];const data=await readFile(file);
        res.writeHead(200,{'content-type':type,'x-content-type-options':'nosniff','cache-control':'no-store'});res.end(data);return;
      }
      let result;
      if(req.method==='GET'&&url.pathname==='/fragment/catalog'){
        const params=fields(url.searchParams,['query']);const query=params.get('query')??'';
        if(query.length>200)throw invalid(400);
        result=await invoke('search_operations',{query,limit:5});
      }else if(req.method==='GET'&&url.pathname==='/fragment/operation'){
        const params=fields(url.searchParams,['operation_id']);
        result=await invoke('inspect_operation',{operation_id:operation(params.get('operation_id'))});
      }else if(req.method==='POST'&&url.pathname==='/fragment/preview'){
        const params=await formBody(req);let parameters;
        try{parameters=JSON.parse(params.get('parameters'));}catch{throw invalid(400);}
        if(!parameters||typeof parameters!=='object'||Array.isArray(parameters))throw invalid(400);
        finite(parameters);
        result=await invoke('preview_request',{operation_id:operation(params.get('operation_id')),parameters,idempotency_key:'htmx-synthetic-preview-001'});
      }else{req.resume();failure(res,404);return;}
      html(res,fragment(result),result.ok?200:422);
    }catch(error){if(!res.headersSent)failure(res,[400,413,415].includes(error.status)?error.status:500);else res.end();}
  });
  await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(port,'127.0.0.1',resolve);});
  return {server,stats};
}
if(process.argv[1]&&fileURLToPath(import.meta.url)===path.resolve(process.argv[1])){
  if(!process.env.SMS_MCP_ENTRY)throw new Error('Set SMS_MCP_ENTRY to the installed fixed adapter src/cli.js');
  const {server}=await startServer({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard:process.env.SMS_MCP_GUARD});
  console.log('Local htmx planner: http://127.0.0.1:8773/');
  process.once('SIGINT',()=>{server.close();server.closeAllConnections();});
}
