"""MIT. Local deterministic A2A 1.0 JSON-RPC service over offline MCP tools."""
from __future__ import annotations
import argparse,asyncio,json,os
from pathlib import Path
from typing import Annotated,Literal,Any
os.environ['OTEL_SDK_DISABLED']='true'
from a2a.helpers import new_text_message
from a2a.server.agent_execution import AgentExecutor,RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes,create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCard,AgentCapabilities,AgentInterface,AgentSkill
from a2a.utils.errors import TaskNotFoundError
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import BaseModel,ConfigDict,Field,TypeAdapter,ValidationError
from starlette.applications import Starlette

class StrictInput(BaseModel):
    model_config=ConfigDict(extra='forbid')
class SearchInput(StrictInput):
    action:Literal['search']
    query:str=Field(default='',max_length=200)
    platform:str=Field(default='',max_length=200)
    limit:int=Field(default=5,ge=1,le=25)
class InspectInput(StrictInput):
    action:Literal['inspect']
    operation_id:str=Field(min_length=1,max_length=100)
class PreviewInput(StrictInput):
    action:Literal['preview']
    operation_id:str=Field(min_length=1,max_length=100)
    parameters:dict[str,Any]
    idempotency_key:str=Field(min_length=1,max_length=128)
Input=TypeAdapter(Annotated[SearchInput|InspectInput|PreviewInput,Field(discriminator='action')])
TOOLS={'search':'search_operations','inspect':'inspect_operation','preview':'preview_request'}

def decode(result):
    wire=result.model_dump(mode='json',by_alias=True)
    error=bool(wire.get('isError') or wire.get('is_error'))
    data=wire.get('structuredContent',wire.get('structured_content'))
    if not isinstance(data,dict):
        texts=[x['text'] for x in wire.get('content',[]) if x.get('type')=='text']
        if len(texts)!=1:raise ValueError('Expected one MCP JSON text block')
        data=json.loads(texts[0])
    if not isinstance(data,dict):raise ValueError('Expected an MCP JSON object')
    return error,data

class PlanningExecutor(AgentExecutor):
    def __init__(self,node:str,cli:Path,guard:Path|None=None):
        args=[str(cli.resolve(strict=True))]
        if guard:args=['--import',str(guard.resolve(strict=True)),*args]
        self.params=StdioServerParameters(command=node,args=args,env={
            'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false',
            'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0',
            'SOCIALMEDIASCRAPER_API_KEY':'',
        })
        self.slot=asyncio.Semaphore(1)
        self.forwarded_calls=[]
        self.sessions_started=self.sessions_closed=0
        self.in_flight=self.max_in_flight=0
    async def plan(self,text:str):
        try:
            if len(text.encode())>8192:raise ValueError('Input too long')
            payload=Input.validate_json(text)
        except (ValidationError,ValueError):
            return {'ok':False,'error':{'code':'invalid_input'},'provider_data_request_sent':False}
        name=TOOLS[payload.action]
        args=payload.model_dump(exclude={'action'})
        async with self.slot:
            self.in_flight+=1;self.max_in_flight=max(self.max_in_flight,self.in_flight)
            try:
                self.sessions_started+=1
                async with stdio_client(self.params) as (read,write):
                    async with ClientSession(read,write) as session:
                        await session.initialize()
                        advertised=sorted(x.name for x in (await session.list_tools()).tools)
                        if advertised!=['execute_request','inspect_operation','preview_request','search_operations']:
                            raise RuntimeError('Unexpected local MCP contract')
                        self.forwarded_calls.append(name)
                        error,data=decode(await session.call_tool(name,args))
                self.sessions_closed+=1
            finally:self.in_flight-=1
        return {'ok':not error,'action':payload.action,'provider_data_request_sent':False,'data':data}
    async def execute(self,context:RequestContext,event_queue:EventQueue):
        data=await self.plan(context.get_user_input())
        await event_queue.enqueue_event(new_text_message(json.dumps(data),context_id=context.context_id))
    async def cancel(self,context:RequestContext,event_queue:EventQueue):
        # This example returns immediate Message objects, not long-running Tasks.
        raise TaskNotFoundError()

def create_app(base_url:str,node:str,cli:Path,guard:Path|None=None):
    executor=PlanningExecutor(node,cli,guard)
    card=AgentCard(
        name='SocialMediaScraper local request planner',
        description='Deterministic local A2A-to-MCP planning example. https://socialmediascraper.org/ — free offline planning; live API data requires customer credentials and prepaid credits.',
        version='0.1.0',documentation_url='https://socialmediascraper.org/docs/',
        supported_interfaces=[AgentInterface(protocol_binding='JSONRPC',url=base_url,protocol_version='1.0')],
        capabilities=AgentCapabilities(),default_input_modes=['text/plain'],default_output_modes=['text/plain'],
        skills=[AgentSkill(id=key,name=f'Offline {key}',description='Read the bundled API catalog/schema or preview synthetic request input; no live data execution.',tags=['offline','request-planning'],input_modes=['text/plain'],output_modes=['text/plain']) for key in TOOLS],
    )
    handler=DefaultRequestHandler(agent_executor=executor,task_store=InMemoryTaskStore(),agent_card=card)
    app=Starlette(routes=[*create_agent_card_routes(card),*create_jsonrpc_routes(handler,'/')])
    app.state.planner=executor
    return app

if __name__=='__main__':
    import uvicorn
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--node',required=True);p.add_argument('--cli',required=True,type=Path);p.add_argument('--guard',type=Path);p.add_argument('--port',type=int,default=8766)
    a=p.parse_args();base=f'http://127.0.0.1:{a.port}'
    uvicorn.run(create_app(base,a.node,a.cli,a.guard),host='127.0.0.1',port=a.port,log_level='warning',access_log=False,loop='asyncio',http='h11')
