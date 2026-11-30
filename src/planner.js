import { readFileSync } from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
export const spec = JSON.parse(readFileSync(new URL('../catalog/openapi.json', import.meta.url), 'utf8'));
export const ORIGIN = 'https://socialmediascraper.org';
export const warning = 'Offline price snapshot, not a live quote or server billing cap. Paid execution needs separate operator opt-in, customer key, positive process budget and explicit price/version approval. No automatic retry, pagination or top-up.';
export class InputError extends Error {}
const fail = message => { throw new InputError(message); };
export const operations = new Map(Object.entries(spec.paths).flatMap(([path, methods]) => Object.entries(methods).filter(([m]) => ['get','post'].includes(m)).map(([method, op]) => [op.operationId, {...op, path, method: method.toUpperCase()}])));
const ajv = new Ajv2020({strict: false, allErrors: false, coerceTypes: false, useDefaults: false});
const validators = new Map();
export function money(value) {
  if (typeof value !== 'string' || !/^(0|[1-9]\d{0,6})(\.\d{1,9})?$/.test(value)) fail('USD must be a nonnegative decimal string with at most 9 fractional places');
  const [whole, frac=''] = value.split('.');
  const units = BigInt(whole)*1000000000n + BigInt(frac.padEnd(9,'0'));
  if (units > 1000000n*1000000000n) fail('USD is outside supported bounds');
  return units;
}
export const dollars = units => `${units/1000000000n}.${String(units%1000000000n).padStart(9,'0')}`;
export function operation(id) {const op=operations.get(id); if (!op) fail('Unknown operation_id; search the catalog first'); return op;}
export function schemaFor(op) {
  if (op.method === 'POST') return {...op.requestBody.content['application/json'].schema, additionalProperties:false};
  const params=op.parameters.filter(p=>p.in==='query');
  return {type:'object', properties:Object.fromEntries(params.map(p=>[p.name,p.schema])), required:params.filter(p=>p.required).map(p=>p.name), additionalProperties:false};
}
const forbidden = new Set(['apikey','authorization','password','secret','token','accesstoken','headers']);
function safeInputs(value, depth=0) {
  if (depth>20) fail('Input nesting exceeds 20 levels');
  if (typeof value==='number' && !Number.isFinite(value)) fail('Nonfinite numbers forbidden');
  if (value && typeof value==='object') {
    for (const [key,item] of Object.entries(value)) {
      if (forbidden.has(key.toLowerCase().replace(/[^a-z]/g,'')) || ['__proto__','prototype','constructor'].includes(key)) fail('Credentials, headers and unsafe keys must not be supplied as parameters');
      safeInputs(item,depth+1);
    }
  } else if (typeof value==='string' && /^https?:\/\//i.test(value)) {
    let url;try {url=new URL(value);} catch {fail('Invalid URL parameter');}
    if (url.username || url.password || [...url.searchParams.keys()].some(k=>forbidden.has(k.toLowerCase().replace(/[^a-z]/g,'')))) fail('Credential-bearing URLs forbidden');
  }
}
export function requiredGroups(op) {
  const properties=schemaFor(op).properties;
  return (op['x-required-any-of']||[]).map(group=>group.map(key=>{
    if(Object.hasOwn(properties,key))return key;
    const snake=key.replace(/[A-Z]/g,c=>'_'+c.toLowerCase());
    if(Object.hasOwn(properties,snake))return snake;
    fail('Catalog alternative-field metadata cannot be resolved to schema');
  }));
}
export function searchOperations({query='',platform='',offset=0,limit=20}={}) {
  if (typeof query!=='string'||typeof platform!=='string'||Math.max(query.length,platform.length)>200||!Number.isInteger(offset)||offset<0||offset>100000||!Number.isInteger(limit)||limit<1||limit>100) fail('Invalid search arguments');
  const matches=[...operations.values()].filter(op=>(op.operationId+' '+op.summary).toLowerCase().includes(query.toLowerCase())&&(!platform||op.tags.some(t=>t.toLowerCase()===platform.toLowerCase())));
  return {ok:true,total:matches.length,offset,operations:matches.slice(offset,offset+limit).map(op=>({operation_id:op.operationId,summary:op.summary,platforms:op.tags,method:op.method,snapshot_usd:op['x-price'].amount_usd,published_status_snapshot:op['x-live-status']})),spec_version:spec.info.version,request_sent:false,warning};
}
export function inspectOperation({operation_id}) {
  const op=operation(operation_id);
  return {ok:true,operation_id,method:op.method,path:op.path,summary:op.summary,input_schema:schemaFor(op),required_any_of:requiredGroups(op),source_required_any_of:op['x-required-any-of']||[],pagination_fields:op['x-pagination-fields']||[],price_snapshot:op['x-price'],published_status_snapshot:op['x-live-status'],spec_version:spec.info.version,request_sent:false,warning};
}
export function previewRequest({operation_id,parameters={},idempotency_key,request_count=1,max_total_usd}) {
  const op=operation(operation_id);
  if (typeof idempotency_key!=='string'||!/^[A-Za-z0-9_.:-]{8,128}$/.test(idempotency_key)) fail('Idempotency key must contain 8-128 safe ASCII characters');
  if (!Number.isInteger(request_count)||request_count<1||request_count>1000) fail('Invalid request_count');
  if (!parameters||Array.isArray(parameters)||typeof parameters!=='object') fail('parameters must be an object');
  safeInputs(parameters);
  if (Buffer.byteLength(JSON.stringify(parameters))>65536) fail('Parameters exceed 64 KiB');
  if (!validators.has(operation_id)) validators.set(operation_id,ajv.compile(schemaFor(op)));
  if (!validators.get(operation_id)(parameters)) fail('Parameters do not match operation schema');
  for (const group of requiredGroups(op)) if (!group.some(k=>parameters[k]!==undefined&&parameters[k]!==null&&parameters[k]!==''&&(!Array.isArray(parameters[k])||parameters[k].length))) fail('Missing at least one alternative required field');
  const price=op['x-price'];
  if (price.currency!=='USD'||price.billing_basis!=='request'||price.unit_scale!==1000000000) fail('Unsupported price basis');
  const unit=money(price.amount_usd);
  if (unit!==BigInt(price.amount_units)) fail('Catalog price units disagree');
  if (!/^\/v1\/[A-Za-z0-9_/-]+$/.test(op.path)||op.path.includes('..')) fail('Unsupported catalog path');
  const url=new URL(op.path,ORIGIN);
  if (op.method==='GET') for (const [k,v] of Object.entries(parameters)) for (const item of Array.isArray(v)?v:[v]) url.searchParams.append(k,String(item));
  const total=unit*BigInt(request_count);
  return {ok:true,operation_id,method:op.method,url:url.href,body:op.method==='POST'?structuredClone(parameters):null,idempotency_key,estimated_unit_usd:dollars(unit),request_count,estimated_total_usd:dollars(total),within_snapshot_budget:max_total_usd===undefined?null:total<=money(max_total_usd),budget_is_enforced:false,price_version:price.version,spec_version:spec.info.version,request_sent:false,execution_component_available:true,warning};
}
