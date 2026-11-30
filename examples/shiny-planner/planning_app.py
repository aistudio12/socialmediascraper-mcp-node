"""MIT. Local Shiny Core UI for genuine stdio MCP request planning."""
from __future__ import annotations
import asyncio,json
from pathlib import Path
from dataclasses import dataclass
from typing import Any
from shiny import App,Inputs,Outputs,Session,reactive,render,ui
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
STATS:dict[str,Any]={'started':0,'closed':0,'tools':[]}
@dataclass(frozen=True)
class Settings:
    node:Path
    cli:Path
    guard:Path|None

async def invoke_tool(settings:Settings,name:str,arguments:dict[str,Any])->dict[str,Any]:
    """Own one genuine stdio session per CLI command and close it before output."""
    if name not in {'search_operations','inspect_operation','preview_request'}:
        raise ValueError('Unsupported planning tool')
    args=[str(settings.cli.resolve(strict=True))]
    if settings.guard:args=['--import',str(settings.guard.resolve(strict=True)),*args]
    params=StdioServerParameters(command=str(settings.node.resolve(strict=True)),args=args,env={
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0',
        'SOCIALMEDIASCRAPER_API_KEY':'',
    })
    STATS['started']+=1
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools=sorted(x.name for x in (await session.list_tools()).tools)
            if tools!=['execute_request','inspect_operation','preview_request','search_operations']:
                raise RuntimeError('Unexpected fixed local MCP contract')
            STATS['tools'].append(name)
            wire=(await session.call_tool(name,arguments)).model_dump(mode='json',by_alias=True)
    STATS['closed']+=1
    data=wire.get('structuredContent',wire.get('structured_content'))
    if not isinstance(data,dict):
        chunks=[x['text'] for x in wire.get('content',[]) if x.get('type')=='text']
        if len(chunks)!=1:raise ValueError('Expected one local MCP result')
        data=json.loads(chunks[0])
    return {'ok':not bool(wire.get('isError') or wire.get('is_error')),
            'tool':name,'provider_data_request_sent':False,'data':data}


def create_app(node:Path,cli:Path,guard:Path|None=None):
    settings=Settings(node,cli,guard)
    app_ui=ui.page_fluid(
        ui.h1('SocialMediaScraper — local Shiny planner'),
        ui.p(ui.a('socialmediascraper.org',href='https://socialmediascraper.org/'),' · ',ui.a('API documentation',href='https://socialmediascraper.org/docs/'),' · ',ui.a('Current pricing',href='https://socialmediascraper.org/pricing/')),
        ui.p('Free local planning, no model or customer key. API data requires your own account/key and prepaid credits. Synthetic inputs only; never paste secrets. This local Python/Node app is not a Shinylive app.'),
        ui.input_text('query','Catalog query',value='tiktok'),
        ui.input_numeric('limit','Result limit',value=5,min=1,max=25),
        ui.input_action_button('search','Search catalog'),
        ui.input_text('operation','Operation ID',value='tiktok_profile'),
        ui.input_action_button('inspect','Inspect operation'),
        ui.input_text_area('parameters','Synthetic JSON parameters',value='{"handle":"synthetic_example"}',rows=3),
        ui.input_action_button('preview','Preview only'),
        ui.h2('Planning result'),ui.output_text('result',container=ui.tags.pre),
        title='SocialMediaScraper local Shiny planner',
    )
    def server(input:Inputs,output:Outputs,session:Session):
        result_value=reactive.Value('Choose a local planning action.')
        lock=asyncio.Lock()
        async def run(name:str,arguments:dict[str,Any]):
            # Serialize clicks within this browser session; no automatic retries.
            async with lock:
                result_value.set('Working on the local stdio MCP...')
                try:
                    result=await invoke_tool(settings,name,arguments)
                    result_value.set(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
                except Exception:
                    # No raw protocol exception, submitted parameters or secrets echoed.
                    result_value.set(json.dumps({'ok':False,'error':'Local MCP planning failed; inspect local setup. No retry was attempted.','provider_data_request_sent':False}))
        def error(message:str):
            result_value.set(json.dumps({'ok':False,'error':message,'provider_data_request_sent':False}))
        @reactive.effect
        @reactive.event(input.search)
        async def search():
            query=input.query();limit=input.limit()
            if len(query)>200 or not isinstance(limit,(int,float)) or not float(limit).is_integer() or not 1<=limit<=25:
                error('Use query up to200 characters and integer limit1–25');return
            await run('search_operations',{'query':query,'limit':int(limit)})
        @reactive.effect
        @reactive.event(input.inspect)
        async def inspect():
            operation=input.operation()
            if not 1<=len(operation)<=100:error('Operation ID must contain1–100 characters');return
            await run('inspect_operation',{'operation_id':operation})
        @reactive.effect
        @reactive.event(input.preview)
        async def preview():
            operation=input.operation();raw=input.parameters()
            if not 1<=len(operation)<=100 or len(raw.encode())>8192:
                error('Input exceeds local planning limits');return
            try:
                def reject(value):raise ValueError('Nonfinite input')
                parameters=json.loads(raw,parse_constant=reject)
                if not isinstance(parameters,dict):raise ValueError('Object required')
            except ValueError:
                error('Parameters must be a finite JSON object; input not echoed');return
            await run('preview_request',{'operation_id':operation,'parameters':parameters,'idempotency_key':'shiny-synthetic-preview-001'})
        @render.text
        def result():return result_value.get()
    return App(app_ui,server)

if __name__=='__main__':
    import argparse,uvicorn
    parser=argparse.ArgumentParser()
    parser.add_argument('--node',type=Path,required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path)
    parser.add_argument('--port',type=int,default=8769)
    args=parser.parse_args()
    uvicorn.run(create_app(args.node,args.cli,args.guard),host='127.0.0.1',port=args.port,access_log=False,loop='asyncio')
