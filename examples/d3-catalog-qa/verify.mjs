// MIT. D3 data preprocessing checks around a real SDK session.
import assert from 'node:assert/strict';
import { csvParse } from 'd3-dsv';
import { run,strictJson,normalizeCatalog,normalizeParameters,summarize } from './catalog_qa.mjs';
const [node,cli] = process.argv.slice(2);
const result = await run({node,cli,guard:new URL('./deny_network.mjs',import.meta.url).pathname});
assert.equal(result.rows.length,197);assert.equal(new Set(result.rows.map(x=>x.operation_id)).size,197);
assert.equal(result.methods.reduce((n,x)=>n+x.count,0),197);
assert.deepEqual(result.validation.tools,['execute_request','inspect_operation','preview_request','search_operations']);
assert.deepEqual(result.validation.child_guard_counts,[0]);assert.equal(result.validation.real_tool_calls,5);
assert.equal(result.preview.request_sent,false);assert.equal(result.preview.method,'GET');
const parsed=csvParse(result.csv);for(let i=0;i<197;i++)assert.equal(parsed[i].summary,result.rows[i].summary);
assert.equal(JSON.parse(strictJson(result)).rows.length,197);
const syntheticPage={request_sent:false,spec_version:'synthetic-only',operations:[{operation_id:'synthetic',method:'GET',summary:'synthetic comma, quote" and newline\nΩ',platforms:['synthetic'],snapshot_usd:null,published_status_snapshot:null}]};
const syntheticRows=normalizeCatalog([syntheticPage]);assert.equal(syntheticRows[0].snapshot_usd,null);
const fixtureCsv=summarize(syntheticRows).csv;assert.equal(csvParse(fixtureCsv)[0].summary,syntheticRows[0].summary);
assert.equal(csvParse(fixtureCsv)[0].snapshot_usd,''); // CSV null is empty text, not JSON null.
const params=normalizeParameters({request_sent:false,operation_id:'synthetic',input_schema:{properties:{flag:{type:['boolean','null'],default:false},count:{type:'integer',default:0}},required:['flag']}});
assert.equal(params[0].nullable,true);assert.equal(params[0].default_value,false);assert.equal(params[0].required,true);assert.equal(params[1].default_value,0);
for(const bad of [NaN,Infinity,-Infinity,1n,undefined]) assert.throws(()=>strictJson({bad}));
assert.throws(()=>normalizeCatalog([{...syntheticPage,operations:[{...syntheticPage.operations[0],snapshot_usd:NaN}]}]));
assert.throws(()=>normalizeCatalog([syntheticPage,syntheticPage]));
const report={node:process.version,d3_array:'3.2.5',d3_dsv:'3.0.2',mcp_client:'2.4.0',operations:197,
  methods:result.methods,post_operations:result.post_ids.length,parameters_inspected:result.parameters.length,
  real_sessions:1,real_tool_calls:5,session_closed:true,child_guard_counts:result.validation.child_guard_counts,
  csv_catalog_rows:parsed.length,synthetic_csv_roundtrip:true,synthetic_nullable_false_zero_preserved:true,
  strict_json_invalid_values_rejected:5,duplicate_and_bad_price_rejected:true,provider_calls:0,paid_calls:0,model_calls:0};
console.log(JSON.stringify(report,null,2));
