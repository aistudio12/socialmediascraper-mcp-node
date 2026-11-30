import https from 'node:https';
import { createHash } from 'node:crypto';
import { InputError, money, dollars, previewRequest } from './planner.js';
export const MAX_RESPONSE_BYTES=2*1024*1024;
export const TIMEOUT_MS=45000;
const fail=message=>{throw new InputError(message);};
export class Ledger {
  #spent=new Map(); #attempts=new Map();
  reserve(key,id,cost,ceiling) {
    // Entire check + mutation is synchronous, before any await: atomic within this JS process.
    const account=createHash('sha256').update(key).digest('hex');
    const attempts=this.#attempts.get(account)||new Set();
    if (attempts.has(id)) fail('Idempotency key already attempted in this process; no retry sent');
    const spent=this.#spent.get(account)||0n;
    if (spent+cost>ceiling) fail('Conservative snapshot process budget exceeded; no request sent');
    if (attempts.size>=100000) fail('Process idempotency ledger capacity reached; no request sent');
    attempts.add(id);this.#attempts.set(account,attempts);this.#spent.set(account,spent+cost);
    return dollars(ceiling-spent-cost);
  }
}
export function redact(value,key,depth=0) {
  if (depth>50) return '[TRUNCATED_NESTING]';
  if (typeof value==='string') return value.split(key).join('[REDACTED]');
  if (Array.isArray(value)) return value.map(v=>redact(v,key,depth+1));
  if (value&&typeof value==='object') return Object.fromEntries(Object.entries(value).map(([k,v])=>[redact(k,key,depth+1),redact(v,key,depth+1)]));
  return value;
}
export function sendBounded(plan,key,request=https.request) {
  const url=new URL(plan.url);
  if (url.protocol!=='https:'||url.hostname!=='socialmediascraper.org'||url.port||url.username||url.password||url.hash||!/^\/v1\/[A-Za-z0-9_/-]+$/.test(url.pathname)||url.pathname.includes('..')||!['GET','POST'].includes(plan.method)) fail('Transport destination outside fixed official API boundary');
  return new Promise(resolve=>{
    let settled=false,req,timer;
    const finish=result=>{if(!settled){settled=true;clearTimeout(timer);resolve(result);}};
    const unknown=error=>finish({ok:false,request_sent:true,may_have_been_billed:true,error});
    const payload=plan.body===null?null:Buffer.from(JSON.stringify(plan.body));
    const headers={'x-api-key':key,'Idempotency-Key':plan.idempotency_key,'Accept':'application/json','Accept-Encoding':'identity','User-Agent':'SocialMediaScraper-Node-MCP/0.1.0'};
    if(payload){headers['Content-Type']='application/json';headers['Content-Length']=payload.length;}
    timer=setTimeout(()=>{unknown('Network deadline exceeded; outcome unknown, no retry, reservation retained');req?.destroy();},TIMEOUT_MS);
    try {
      // Native HTTPS performs one request and does not follow redirects.
      req=request(url,{method:plan.method,headers,agent:false},res=>{
        const status=res.statusCode;
        if(!status||status<200||status>=300){unknown('API rejected request or redirect; no retry; reservation retained');res.destroy();return;}
        if(res.headers['content-encoding']&&res.headers['content-encoding']!=='identity'){unknown('Unsupported compressed response; reservation retained');res.destroy();return;}
        const parts=[];let size=0;
        res.on('data',chunk=>{size+=chunk.length;if(size>MAX_RESPONSE_BYTES){unknown('Response exceeds 2 MiB local limit; reservation retained');res.destroy();req.destroy();}else parts.push(chunk);});
        res.on('error',()=>unknown('Response outcome unknown; no retry, reservation retained'));
        res.on('aborted',()=>unknown('Response aborted; no retry, reservation retained'));
        res.on('close',()=>{if(!res.complete)unknown('Incomplete response; no retry, reservation retained');});
        res.on('end',()=>{
          if(settled)return;
          try{const raw=new TextDecoder('utf-8',{fatal:true}).decode(Buffer.concat(parts));const data=JSON.parse(raw);finish({ok:true,http_status:status,data:redact(data,key),request_sent:true,content_is_untrusted:true});}
          catch{unknown('Unsupported JSON response; no retry, reservation retained');}
        });
      });
      req.on('error',()=>unknown('Network outcome unknown; no retry, reservation retained'));
      req.end(payload);
    } catch {unknown('Transport outcome unknown; no retry, reservation retained');}
  });
}
export function createExecutor({enabled=false,apiKey='',budgetUsd='0'}={}, {ledger=new Ledger(),send=sendBounded}={}) {
  return async function executeRequest(args) {
    if(enabled!==true||args.confirm_paid_request!==true) fail('Paid execution disabled or explicit confirmation missing; no request sent');
    if(typeof apiKey!=='string'||apiKey.length<8||apiKey.length>2048||!/^[\x21-\x7e]+$/.test(apiKey)) fail('Configure a valid customer API key in the process environment');
    const ceiling=money(budgetUsd);if(ceiling<=0n)fail('Set a positive process budget');
    // Cost-sensitive request count is always one; reject ambiguous count/ceiling overrides.
    if('request_count' in args||'max_total_usd' in args)fail('Execution accepts one request only');
    if(JSON.stringify(args).includes(apiKey))fail('Do not supply customer credentials in tool arguments');
    const plan=previewRequest(args),cost=money(plan.estimated_unit_usd);
    if(money(args.confirmed_unit_usd)!==cost||args.confirmed_price_version!==plan.price_version)fail('Price/version confirmation differs from snapshot');
    const remaining=ledger.reserve(apiKey,args.idempotency_key,cost,ceiling);
    let result;
    try{result=await send(plan,apiKey);}catch{result={ok:false,request_sent:true,may_have_been_billed:true,error:'Unexpected transport outcome; reservation retained, no retry'};}
    return {...redact(result,apiKey),idempotency_key:args.idempotency_key,reserved_snapshot_usd:dollars(cost),remaining_snapshot_process_budget_usd:remaining,price_version:plan.price_version,budget_scope:'Process-local per API key; resets on restart, not shared across workers, not a server billing cap',warning:'Actual charges can change; verify live prices separately. Snapshot reservation retained after every attempt, including failures.'};
  };
}
