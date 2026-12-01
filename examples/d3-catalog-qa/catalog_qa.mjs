// MIT. Real local MCP metadata transformed with d3-array and d3-dsv.
import { pathToFileURL } from 'node:url';
import { Client } from '@modelcontextprotocol/client';
import { StdioClientTransport } from '@modelcontextprotocol/client/stdio';
import { flatRollup, ascending } from 'd3-array';
import { csvFormat, csvParse } from 'd3-dsv';

const columns = ['operation_id','method','platforms_json','summary','snapshot_usd','snapshot_status','spec_version'];
export function normalizeCatalog(pages) {
  const seen = new Set();
  return pages.flatMap(page => {
    if (page.request_sent !== false || !Array.isArray(page.operations)) throw Error('Expected offline catalog page');
    return page.operations.map(op => {
      if (typeof op.operation_id !== 'string' || seen.has(op.operation_id)) throw Error('Missing/duplicate operation id');
      seen.add(op.operation_id);
      if (!['GET','POST'].includes(op.method) || typeof op.summary !== 'string') throw Error('Unexpected operation shape');
      if (!Array.isArray(op.platforms) || !op.platforms.every(x=>typeof x==='string')) throw Error('Unexpected tags');
      if (op.snapshot_usd != null && (typeof op.snapshot_usd !== 'string' || !/^\d+(\.\d+)?$/.test(op.snapshot_usd))) throw Error('Expected decimal price string or null');
      if (op.published_status_snapshot != null && typeof op.published_status_snapshot !== 'string') throw Error('Expected status string or null');
      return {operation_id:op.operation_id, method:op.method, platforms_json:JSON.stringify(op.platforms),
        summary:op.summary, snapshot_usd:op.snapshot_usd ?? null,
        snapshot_status:op.published_status_snapshot ?? null, spec_version:page.spec_version};
    });
  });
}
export function normalizeParameters(detail) {
  if (detail.request_sent !== false || !detail.input_schema || typeof detail.input_schema.properties !== 'object') throw Error('Expected inspected object schema');
  const required = new Set(detail.input_schema.required ?? []);
  return Object.entries(detail.input_schema.properties).map(([name,schema])=>{
    const types = Array.isArray(schema.type) ? schema.type : schema.type ? [schema.type] : [];
    return {operation_id:detail.operation_id,name,types,required:required.has(name),
      nullable:types.includes('null'),has_default:Object.hasOwn(schema,'default'),default_value:schema.default ?? null};
  }); // Does not resolve anyOf/$ref or alternative required-field groups.
}
export function strictJson(value) {
  return JSON.stringify(value,(_key,item)=>{
    if (typeof item==='number' && !Number.isFinite(item)) throw Error('Nonfinite number cannot be exported');
    if (typeof item==='bigint' || typeof item==='undefined') throw Error('Unsupported strict JSON value');
    return item;
  });
}
export function summarize(rows) {
  const methods = flatRollup(rows, group=>group.length, row=>row.method)
    .map(([method,count])=>({method,count})).sort((a,b)=>ascending(a.method,b.method));
  const postIds = rows.filter(row=>row.method==='POST').map(row=>row.operation_id).sort(ascending);
  const missingSnapshotPrices = rows.filter(row=>row.snapshot_usd===null).map(row=>row.operation_id);
  const csv = csvFormat(rows, columns);
  const parsed = csvParse(csv);
  if (parsed.length!==rows.length || JSON.stringify(parsed.columns)!==JSON.stringify(columns)) throw Error('CSV shape mismatch');
  return {methods,postIds,missingSnapshotPrices,csv,columns};
}
export async function collect({node,cli,guard}) {
  const transport = new StdioClientTransport({command:node,args:guard?['--import',guard,cli]:[cli],
    env:{SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS:'false',SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD:'0',SOCIALMEDIASCRAPER_API_KEY:''},stderr:'pipe'});
  let stderr='';transport.stderr?.on('data',chunk=>{stderr+=chunk.toString()});
  const client = new Client({name:'socialmediascraper-d3-catalog-qa',version:'0.0.0'});
  const pages=[], details=[], previews=[];let calls=0;let tools=[];
  async function invoke(name,args){calls++;const wire=await client.callTool({name,arguments:args});if(wire.isError)throw Error('MCP rejected fixed metadata input');return wire.structuredContent??JSON.parse(wire.content.find(x=>x.type==='text').text)}
  try {
    await client.connect(transport);tools=(await client.listTools()).tools.map(x=>x.name).sort();
    for (const offset of [0,100]) pages.push(await invoke('search_operations',{offset,limit:100}));
    for (const operation_id of ['tiktok_profile','facebook_adlibrary_search_ads_post']) details.push(await invoke('inspect_operation',{operation_id}));
    previews.push(await invoke('preview_request',{operation_id:'tiktok_profile',parameters:{handle:'synthetic D3 Ω & example'},idempotency_key:'d3-synthetic-0001'}));
  } finally {await client.close()}
  return {pages,details,previews,calls,tools,session_closed:true,guard_counts:[...stderr.matchAll(/offline_network_guard_blocked=(\d+)/g)].map(x=>Number(x[1]))};
}
export async function run(options) {
  const raw = await collect(options);const rows=normalizeCatalog(raw.pages);const qa=summarize(rows);
  if(rows.length!==197 || raw.pages.some(x=>x.total!==197))throw Error('Unexpected fixed catalog size');
  return {website:'https://socialmediascraper.org/',snapshot:true,spec_version:raw.pages[0].spec_version,
    rows,parameters:raw.details.flatMap(normalizeParameters),methods:qa.methods,post_ids:qa.postIds,
    missing_snapshot_prices:qa.missingSnapshotPrices,csv:qa.csv,preview:raw.previews[0],
    validation:{real_sessions:1,real_tool_calls:raw.calls,tools:raw.tools,session_closed:raw.session_closed,child_guard_counts:raw.guard_counts,provider_calls:0,paid_calls:0}};
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const [node,cli,guard]=process.argv.slice(2);if(!node||!cli)throw Error('Usage: node catalog_qa.mjs NODE_PATH MCP_ENTRY [GUARD_PATH]');
  console.log(strictJson(await run({node,cli,guard})));
}
