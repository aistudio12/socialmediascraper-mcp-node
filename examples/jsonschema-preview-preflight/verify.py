"""MIT. Offline SDK integration and local error-pointer checks."""
import asyncio
import importlib.metadata
import json
import os
from pathlib import Path
import sys
from schema_preflight import demonstrate,report_errors,validator
blocked=[]
def audit(event,args):
    if event=="socket.connect":
        blocked.append(event);raise RuntimeError("Network disabled for local verification")
sys.addaudithook(audit)
result=asyncio.run(demonstrate(Path(os.environ["EXAMPLE_NODE"]),Path(os.environ["EXAMPLE_CLI"]),Path(__file__).with_name("deny_network.mjs").resolve()))
assert [r["core_schema_valid"] for r in result["observations"]]==[True,False,False,True,False,False,True]
assert result["observations"][1]["errors"][0]["instance_pointer"]=="/handle"
assert result["observations"][2]["errors"][0]["keyword"]=="additionalProperties"
assert any(e["keyword"]=="type" and e["instance_pointer"]=="/trim" for e in result["observations"][4]["errors"])
assert any(e["keyword"]=="enum" for e in result["observations"][5]["errors"])
assert result["preview_observations"][2]["adapter_preview_rejected"]
assert result["mcp_session_closed"] and result["real_tool_calls"]==5
synthetic_schema={"type":"object","properties":{"a/b~c":{"type":"integer"}},"additionalProperties":False}
assert report_errors(synthetic_schema,{"a/b~c":"synthetic"})[0]["instance_pointer"]=="/a~1b~0c"
for reference in [{"$ref":"https://example.invalid/schema.json"},{"$dynamicRef":"https://example.invalid/schema.json"}]:
    try:validator(reference)
    except ValueError:pass
    else:raise AssertionError("External reference should be rejected before validator creation")
assert blocked==[]
result.update(python=sys.version.split()[0],jsonschema=importlib.metadata.version("jsonschema"),mcp=importlib.metadata.version("mcp"),
    parent_socket_attempts=len(blocked),local_cases=7,invalid_core_cases_not_sent_to_mcp=4,
    json_pointer_escape_fixture_passed=True,external_reference_policies_rejected=2,model_calls=0)
print(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
