"""MIT. Litestar DI and lifespan ownership of one offline MCP planning session."""
from __future__ import annotations
import argparse,asyncio,json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated,Any,Literal
from litestar import Litestar,Request,get,post
from litestar.datastructures import State
from litestar.di import NamedDependency,Provide
from litestar.exceptions import HTTPException
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import BaseModel,ConfigDict,Field,TypeAdapter,ValidationError

class Envelope(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)
class Search(Envelope):
    action:Literal['search']
    query:str=Field(default='',max_length=200)
    platform:str=Field(default='',max_length=200)
    limit:int=Field(default=5,ge=1,le=25)
class Inspect(Envelope):
    action:Literal['inspect']
    operation_id:str=Field(min_length=1,max_length=100)
class Preview(Envelope):
    action:Literal['preview']
    operation_id:str=Field(min_length=1,max_length=100)
    parameters:dict[str,Any]
    idempotency_key:str=Field(min_length=1,max_length=128)
INPUT=TypeAdapter(Annotated[Search|Inspect|Preview,Field(discriminator='action')])
TOOLS={'search':'search_operations','inspect':'inspect_operation','preview':'preview_request'}

class Planner:
    """Serialize allowed tools on the session owned by the ASGI lifespan."""
    def __init__(self,session:ClientSession):
        self.session=session
        self.lock=asyncio.Lock()
        self.forwarded:list[str]=[]
        self.in_flight=self.max_in_flight=0
        self.closed=False
        self.dependency_resolutions=0
    async def call(self,payload:Search|Inspect|Preview)->dict[str,Any]:
        name=TOOLS[payload.action]
        async with self.lock:
            self.in_flight+=1;self.max_in_flight=max(self.max_in_flight,self.in_flight)
            try:
                self.forwarded.append(name)
                result=await self.session.call_tool(name,payload.model_dump(exclude={'action'}))
            finally:self.in_flight-=1
        wire=result.model_dump(mode='json',by_alias=True)
        data=wire.get('structuredContent',wire.get('structured_content'))
        if not isinstance(data,dict):
            blocks=[x['text'] for x in wire.get('content',[]) if x.get('type')=='text']
            if len(blocks)!=1:raise HTTPException(status_code=502,detail='Unexpected local MCP result')
            data=json.loads(blocks[0])
        if wire.get('isError') or wire.get('is_error'):
            raise HTTPException(status_code=422,detail='Local operation parameters rejected')
        return {'ok':True,'action':payload.action,'provider_data_request_sent':False,'data':data}

async def get_planner(state:State)->Planner:
    """Resolve the same lifespan-owned planner through native Litestar DI."""
    planner:Planner=state.planner
    planner.dependency_resolutions+=1
    return planner

@get('/health')
async def health()->dict[str,Any]:
    return {'ready':True,'mode':'offline-planning','website':'https://socialmediascraper.org/'}

@post('/plan',status_code=200)
async def plan(request:Request,planner:NamedDependency[Planner])->dict[str,Any]:
    if request.headers.get('content-type','').split(';')[0].strip().lower()!='application/json':
        raise HTTPException(status_code=415,detail='Expected application/json')
    try:payload=INPUT.validate_json(await request.body())
    except ValidationError:
        # Do not return ValidationError's supplied input values to callers.
        raise HTTPException(status_code=400,detail='Invalid planning envelope') from None
    return await planner.call(payload)

def create_app(node:str,cli:Path,guard:Path|None=None)->Litestar:
    """Own one genuine stdio session for each native ASGI lifespan."""
    args=[str(cli.resolve(strict=True))]
    if guard:args=['--import',str(guard.resolve(strict=True)),*args]
    params=StdioServerParameters(command=node,args=args,env={
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0',
        'SOCIALMEDIASCRAPER_API_KEY':'',
    })
    @asynccontextmanager
    async def lifespan(app:Litestar)->AsyncIterator[None]:
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                names=sorted(x.name for x in (await session.list_tools()).tools)
                if names!=['execute_request','inspect_operation','preview_request','search_operations']:
                    raise RuntimeError('Unexpected fixed local MCP contract')
                planner=Planner(session);app.state.planner=planner
                app.state.discovered_tools=names
                try:yield
                finally:planner.closed=True
        app.state.stdio_context_closed=True
    return Litestar(route_handlers=[health,plan],
        dependencies={'planner':Provide(get_planner)},lifespan=[lifespan],
        request_max_body_size=16384,openapi_config=None,debug=False)

if __name__=='__main__':
    import uvicorn
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node',required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path)
    parser.add_argument('--port',type=int,default=8767)
    args=parser.parse_args()
    uvicorn.run(create_app(args.node,args.cli,args.guard),host='127.0.0.1',port=args.port,
                loop='asyncio',http='h11',access_log=False,log_level='warning')
