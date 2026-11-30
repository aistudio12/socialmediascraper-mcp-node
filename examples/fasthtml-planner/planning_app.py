"""MIT. Plain HTML forms over a fixed local MCP; no CDN or paid execution."""
from __future__ import annotations
import asyncio, json
from pathlib import Path
from dataclasses import dataclass
from typing import Any
from fasthtml.common import FastHTML, Html, Head, Body, Title, Meta, Main, H1, H2, P, A, Form, Label, Input, Textarea, Button, Pre
from fastcore.xml import to_xml
from starlette.responses import Response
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


def page(result:dict[str,Any]|None=None):
    return Html(Head(Title('SocialMediaScraper offline FastHTML planner'), Meta(charset='utf-8'), Meta(name='viewport',content='width=device-width, initial-scale=1')),
        Body(Main(
            H1('SocialMediaScraper offline planner'),
            P(A('socialmediascraper.org',href='https://socialmediascraper.org/'),' · ',A('API documentation',href='https://socialmediascraper.org/docs/'),' · ',A('Current pricing',href='https://socialmediascraper.org/pricing/')),
            P('Free local planning. Real API data requires your own credentials and prepaid credits. Use synthetic values only; never paste secrets. No data execution button.'),
            H2('Search the fixed catalog'),
            Form(Label('Catalog query',Input(name='query',id='query',value='',maxlength='200')),Label('Limit',Input(name='limit',id='limit',type='number',value='5',min='1',max='25')),Button('Search catalog',type='submit'),action='/catalog',method='get'),
            H2('Inspect an operation'),
            Form(Label('Operation ID',Input(name='operation_id',id='inspect_operation',value='tiktok_profile',maxlength='100')),Button('Inspect operation',type='submit'),action='/operation',method='get'),
            H2('Preview synthetic parameters'),
            Form(Label('Operation ID',Input(name='operation_id',id='preview_operation',value='tiktok_profile',maxlength='100')),Label('Synthetic JSON parameters',Textarea('{"handle":"synthetic_example"}',name='parameters_json',id='parameters_json',maxlength='8192')),Button('Preview only',type='submit'),action='/preview',method='post'),
            H2('Local result'),Pre(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False) if result is not None else 'Choose a local planning action.',id='result'),
        )))

def error(message:str,status:int=400):
    return Response(to_xml(page({'ok':False,'error':message,'provider_data_request_sent':False})),status_code=status,media_type='text/html')

def create_app(node:Path,cli:Path,guard:Path|None=None):
    settings=Settings(node,cli,guard)
    app=FastHTML(default_hdrs=False,htmx=False,htmx4=False,surreal=False,sess_cls=None,canonical=False)
    @app.route('/',methods=['GET'])
    def home():return page()
    @app.route('/catalog',methods=['GET'])
    async def catalog(query:str='',limit:int=5):
        if len(query)>200 or not 1<=limit<=25:return error('Use query up to200 characters and limit1–25')
        return page(await invoke_tool(settings,'search_operations',{'query':query,'limit':limit}))
    @app.route('/operation',methods=['GET'])
    async def operation(operation_id:str):
        if not 1<=len(operation_id)<=100:return error('Operation ID must contain1–100 characters')
        return page(await invoke_tool(settings,'inspect_operation',{'operation_id':operation_id}))
    @app.route('/preview',methods=['POST'])
    async def preview(operation_id:str,parameters_json:str):
        if not 1<=len(operation_id)<=100 or len(parameters_json.encode())>8192:return error('Input exceeds the local planning limit')
        try:
            def reject_constant(value):raise ValueError('Nonfinite value')
            parameters=json.loads(parameters_json,parse_constant=reject_constant)
            if not isinstance(parameters,dict):raise ValueError('Object required')
        except ValueError:return error('Parameters must be a finite JSON object; input not echoed')
        return page(await invoke_tool(settings,'preview_request',{'operation_id':operation_id,'parameters':parameters,'idempotency_key':'fasthtml-synthetic-preview-001'}))
    return app

if __name__=='__main__':
    import argparse,uvicorn
    parser=argparse.ArgumentParser()
    parser.add_argument('--node',type=Path,required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path)
    parser.add_argument('--port',type=int,default=8767)
    args=parser.parse_args()
    uvicorn.run(create_app(args.node,args.cli,args.guard),host='127.0.0.1',port=args.port,access_log=False,loop='asyncio')
