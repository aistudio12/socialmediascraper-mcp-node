"""MIT. Real inspected schemas; JSON Schema preflight is not execution approval."""
from __future__ import annotations
import argparse
import asyncio
from copy import deepcopy
import json
from pathlib import Path
from jsonschema import Draft202012Validator
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

CASES = [
    ("tiktok_profile", {"handle":"synthetic Ω & example"}),
    ("tiktok_profile", {"handle":123}),
    ("tiktok_profile", {"handle":"synthetic", "unexpected":True}),
    ("facebook_adlibrary_search_ads_post", {"query":"synthetic", "trim":True, "search_type":"keyword_exact_phrase"}),
    ("facebook_adlibrary_search_ads_post", {"query":"synthetic", "trim":"true", "search_type":"keyword_exact_phrase"}),
    ("facebook_adlibrary_search_ads_post", {"query":"synthetic", "trim":True, "search_type":"not-a-catalog-enum"}),
    ("tiktok_profile", {}),
]

def pointer(parts):
    return "".join("/"+str(part).replace("~","~0").replace("/","~1") for part in parts)

def validator(schema):
    # Example policy: no external reference retrieval, including dynamic references.
    def check(value):
        if isinstance(value, dict):
            for key,item in value.items():
                if key in {"$ref","$dynamicRef"} and (not isinstance(item,str) or not item.startswith("#")):
                    raise ValueError("External schema references are outside this example")
                check(item)
        elif isinstance(value,list):
            for item in value: check(item)
    check(schema)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)

def report_errors(schema, instance):
    original = deepcopy(instance)
    errors = [{"instance_pointer":pointer(error.absolute_path),
               "schema_pointer":pointer(error.absolute_schema_path), "keyword":error.validator}
              for error in validator(schema).iter_errors(instance)]
    assert instance == original
    return sorted(errors,key=lambda row:(row["instance_pointer"],row["schema_pointer"]))

async def demonstrate(node: Path, cli: Path, guard: Path | None):
    args=[str(cli)] if guard is None else ["--import",str(guard),str(cli)]
    params=StdioServerParameters(command=str(node),args=args,env={
        "SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS":"false",
        "SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD":"0", "SOCIALMEDIASCRAPER_API_KEY":""})
    details={}; observations=[]; preview_observations=[]; calls=0
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools=sorted(x.name for x in (await session.list_tools()).tools)
            assert tools==["execute_request","inspect_operation","preview_request","search_operations"]
            for operation_id in ["tiktok_profile","facebook_adlibrary_search_ads_post"]:
                wire=await session.call_tool("inspect_operation",{"operation_id":operation_id});calls+=1
                assert not wire.isError
                data=wire.model_dump(mode="json",by_alias=True)
                detail=data.get("structuredContent")
                if not isinstance(detail,dict):detail=json.loads(next(x["text"] for x in data["content"] if x.get("type")=="text"))
                assert detail["request_sent"] is False
                details[operation_id]=detail
            for index,(operation_id,instance) in enumerate(CASES):
                errors=report_errors(details[operation_id]["input_schema"],instance)
                observations.append({"case":index,"operation_id":operation_id,"core_schema_valid":not errors,"errors":errors})
            # Invalid local types/extra properties/enum cases are never sent to preview.
            # Case6 intentionally probes the distinction between core schema and adapter metadata.
            for index in [0,3,6]:
                operation_id,instance=CASES[index]
                wire=await session.call_tool("preview_request",{"operation_id":operation_id,"parameters":instance,
                    "idempotency_key":f"jsonschema-synthetic-{index:04d}"});calls+=1
                if index==6:
                    assert wire.isError
                    preview_observations.append({"case":index,"core_schema_valid":True,"adapter_preview_rejected":True})
                else:
                    assert not wire.isError
                    data=wire.model_dump(mode="json",by_alias=True);plan=data.get("structuredContent")
                    if not isinstance(plan,dict):plan=json.loads(next(x["text"] for x in data["content"] if x.get("type")=="text"))
                    assert plan["request_sent"] is False
                    preview_observations.append({"case":index,"method":plan["method"],"request_sent":False})
    return {"website":"https://socialmediascraper.org/","synthetic_inputs":True,
        "spec_version":details["tiktok_profile"]["spec_version"],"dialect":"Draft202012Validator, explicit local choice",
        "inspected_schemas":len(details),"observations":observations,"preview_observations":preview_observations,
        "alternative_required_groups":details["tiktok_profile"]["required_any_of"],"mcp_session_closed":True,
        "real_sessions":1,"real_tool_calls":calls,"provider_calls":0,"paid_calls":0}

def main():
    parser=argparse.ArgumentParser(description="Offline inspected-schema preflight. https://socialmediascraper.org/")
    parser.add_argument("--node",type=Path,required=True);parser.add_argument("--cli",type=Path,required=True)
    parser.add_argument("--guard",type=Path)
    args=parser.parse_args()
    print(json.dumps(asyncio.run(demonstrate(args.node.resolve(strict=True),args.cli.resolve(strict=True),
        args.guard.resolve(strict=True) if args.guard else None)),ensure_ascii=False,allow_nan=False))

if __name__=="__main__":main()
