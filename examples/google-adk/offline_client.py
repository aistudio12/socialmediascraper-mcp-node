"""MIT. Model-free Google ADK McpToolset check against a local stdio adapter."""
from __future__ import annotations
import argparse,asyncio,json,os
from pathlib import Path
os.environ['OTEL_SDK_DISABLED']='true'
os.environ['OTEL_TRACES_EXPORTER']='none'
os.environ['OTEL_METRICS_EXPORTER']='none'
from google.adk.agents.invocation_context import InvocationContext
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.sessions import InMemorySessionService
from google.adk.tools.tool_context import ToolContext
from google.adk.tools.mcp_tool import McpToolset,StdioConnectionParams
from mcp import StdioServerParameters
PLANNING={'search_operations','inspect_operation','preview_request'}

def decode(value):
    if not isinstance(value,dict):raise TypeError('Expected the ADK MCP result dictionary')
    error=bool(value.get('isError') or value.get('is_error'))
    data=value.get('structuredContent',value.get('structured_content'))
    if not isinstance(data,dict):
        texts=[x['text'] for x in value.get('content',[]) if x.get('type')=='text']
        if len(texts)!=1:raise ValueError('Expected one MCP JSON text block')
        data=json.loads(texts[0])
    if not isinstance(data,dict):raise TypeError('Expected JSON object from the planning tool')
    return error,data

async def run(node,cli,guard):
    args=[str(cli.resolve(strict=True))]
    if guard:args=['--import',str(guard.resolve(strict=True)),*args]
    params=StdioConnectionParams(server_params=StdioServerParameters(command=node,args=args,env={
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0',
        'SOCIALMEDIASCRAPER_API_KEY':'',
    }),timeout=20)
    discovery=McpToolset(connection_params=params)
    try:
        advertised=sorted(x.name for x in await discovery.get_tools())
        assert advertised==['execute_request','inspect_operation','preview_request','search_operations']
    finally:await discovery.close()
    service=InMemorySessionService()
    session=await service.create_session(app_name='offline_social_planner',user_id='local_synthetic',session_id='local_only')
    # The real ADK context permits agent=None. No Agent, Runner or model is created.
    invocation=InvocationContext(session_service=service,invocation_id='synthetic_planning_check',session=session)
    readonly=ReadonlyContext(invocation)
    context=ToolContext(invocation,function_call_id='synthetic_tool_call')
    selected=McpToolset(connection_params=params,tool_filter=sorted(PLANNING))
    try:
        tools={x.name:x for x in await selected.get_tools(readonly)}
        assert set(tools)==PLANNING
        error,catalog=decode(await tools['search_operations'].run_async(args={'limit':1},tool_context=context))
        assert not error and catalog['total']==197
        error,schema=decode(await tools['inspect_operation'].run_async(args={'operation_id':'tiktok_profile'},tool_context=context))
        assert not error and 'handle' in schema['input_schema']['properties']
        payload={'operation_id':'tiktok_profile','parameters':{'handle':'example_creator'},'idempotency_key':'adk-synthetic-001'}
        error,preview=decode(await tools['preview_request'].run_async(args=payload,tool_context=context))
        assert not error and preview['request_sent'] is False
        invalid={**payload,'parameters':{'handle':'example_creator','unexpected_field':True}}
        error,bad=decode(await tools['preview_request'].run_async(args=invalid,tool_context=context))
        assert error and bad.get('error')
        result={'advertised_tools':advertised,'selected_adk_tools':sorted(tools),'catalog_total':catalog['total'],'inspection_passed':True,'synthetic_preview_request_sent':False,'invalid_input_error_observed':True,'real_adk_invocation_context':True,'agent_created':False,'runner_created':False,'model_calls':0,'provider_calls':0,'paid_calls':0,'execution_tool_called':False,'toolset_filter_is_not_server_authorization':True,'toolsets_close_called':2}
    finally:await selected.close()
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--node',required=True);p.add_argument('--cli',type=Path,required=True);p.add_argument('--guard',type=Path)
    a=p.parse_args();print(json.dumps(asyncio.run(asyncio.wait_for(run(a.node,a.cli,a.guard),75)),indent=2))
