// MIT. One finite JSON command on stdin, then one local planning result.
import {createValidatedPlanner} from './planning_schema.mjs';
let length=0;const chunks=[];
for await(const chunk of process.stdin){length+=chunk.length;if(length>8192){console.error('Input exceeds8192 bytes');process.exitCode=2;break;}chunks.push(chunk);}
if(!process.exitCode){
  let value;
  try{value=JSON.parse(Buffer.concat(chunks).toString('utf8'));}catch{console.error('Expected one JSON command; input not echoed');process.exitCode=2;}
  if(!process.exitCode){
    if(!process.env.SMS_MCP_ENTRY){console.error('Set SMS_MCP_ENTRY to a trusted installed MCP CLI');process.exitCode=2;}
    else{
      try{
        const {run}=createValidatedPlanner({node:process.execPath,cli:process.env.SMS_MCP_ENTRY,guard:process.env.SMS_MCP_GUARD});
        const result=await run(value);console.log(JSON.stringify(result,null,2));if(!result.ok)process.exitCode=2;
      }catch{console.error('Local MCP planning failed; no retry; input not echoed');process.exitCode=1;}
    }
  }
}
