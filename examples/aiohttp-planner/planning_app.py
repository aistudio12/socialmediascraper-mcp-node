"""MIT. Native aiohttp lifecycle and one same-task-owned local stdio MCP."""
from __future__ import annotations
import asyncio,json,math
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from aiohttp import web
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

@dataclass(frozen=True)
class Settings:
    node:Path
    cli:Path
    guard:Path|None=None

class PlannerBroker:
    def __init__(self,settings:Settings):
        self.settings=settings
        self.queue=None
        self.ready=None
        self.task=None
        self.stats={'started':0,'closed':0,'calls':[],'max_parallel':0,'active':0,'same_owner_task':False}

    async def start(self):
        self.queue=asyncio.Queue(maxsize=16)
        self.ready=asyncio.get_running_loop().create_future()
        self.task=asyncio.create_task(self._own(),name='socialmediascraper-mcp-owner')
        try:await self.ready
        except BaseException:
            await self.task
            raise

    async def _own(self):
        owner=asyncio.current_task()
        args=[str(self.settings.cli.resolve(strict=True))]
        if self.settings.guard:args=['--import',str(self.settings.guard.resolve(strict=True)),*args]
        params=StdioServerParameters(command=str(self.settings.node.resolve(strict=True)),args=args,env={
            'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false',
            'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0',
            'SOCIALMEDIASCRAPER_API_KEY':'',
        })
        opened=False
        try:
            async with stdio_client(params) as (read,write):
                async with ClientSession(read,write) as session:
                    opened=True;self.stats['started']+=1
                    await session.initialize()
                    tools=sorted(t.name for t in (await session.list_tools()).tools)
                    if tools!=['execute_request','inspect_operation','preview_request','search_operations']:
                        raise RuntimeError('Unexpected fixed MCP contract')
                    self.ready.set_result(True)
                    while True:
                        job=await self.queue.get()
                        if job is None:break
                        name,arguments,future=job
                        if future.cancelled():continue
                        try:
                            self.stats['active']+=1
                            self.stats['max_parallel']=max(self.stats['max_parallel'],self.stats['active'])
                            self.stats['calls'].append(name)
                            wire=(await session.call_tool(name,arguments)).model_dump(mode='json',by_alias=True)
                            data=wire.get('structuredContent',wire.get('structured_content'))
                            if not isinstance(data,dict):
                                texts=[x['text'] for x in wire.get('content',[]) if x.get('type')=='text']
                                if len(texts)!=1:raise RuntimeError('Expected one result')
                                data=json.loads(texts[0])
                            result={'ok':not bool(wire.get('isError') or wire.get('is_error')),'tool':name,'provider_data_request_sent':False,'data':data}
                            if not future.done():future.set_result(result)
                        except Exception:
                            if not future.done():future.set_exception(RuntimeError('Local MCP planning failed'))
                        finally:self.stats['active']-=1
        except BaseException:
            if not self.ready.done():self.ready.set_exception(RuntimeError('Local MCP startup failed'))
            raise
        finally:
            if opened:self.stats['closed']+=1
            self.stats['same_owner_task']=asyncio.current_task() is owner
            while not self.queue.empty():
                item=self.queue.get_nowait()
                if item is not None and not item[2].done():item[2].set_exception(RuntimeError('Local planner stopped'))

    async def call(self,name:str,arguments:dict[str,Any]):
        if name not in {'search_operations','inspect_operation','preview_request'}:raise web.HTTPBadRequest()
        if not self.task or self.task.done():raise web.HTTPServiceUnavailable()
        future=asyncio.get_running_loop().create_future()
        try:self.queue.put_nowait((name,arguments,future))
        except asyncio.QueueFull:raise web.HTTPServiceUnavailable() from None
        return await future

    async def close(self):
        if self.task:
            if not self.task.done():await self.queue.put(None)
            await self.task

BROKER=web.AppKey('socialmediascraper_planner',PlannerBroker)

@web.middleware
async def local_errors(request,handler):
    try:return await handler(request)
    except web.HTTPException as error:
        return web.json_response({'ok':False,'error':'Local HTTP input rejected; input not echoed','provider_data_request_sent':False},status=error.status)
    except Exception:
        return web.json_response({'ok':False,'error':'Local planning failed; no automatic retry','provider_data_request_sent':False},status=500)

def query(request,allowed):
    if any(k not in allowed or len(request.query.getall(k))!=1 for k in request.query):raise web.HTTPBadRequest()
    return request.query

def operation(value):
    if not isinstance(value,str) or not 1<=len(value)<=100:raise web.HTTPBadRequest()
    return value

def finite(value):
    if isinstance(value,float) and not math.isfinite(value):raise web.HTTPBadRequest()
    if isinstance(value,dict):
        for v in value.values():finite(v)
    elif isinstance(value,list):
        for v in value:finite(v)

def create_app(node:Path,cli:Path,guard:Path|None=None):
    app=web.Application(middlewares=[local_errors],client_max_size=8192)
    app[BROKER]=PlannerBroker(Settings(node,cli,guard))
    async def connection(app):
        await app[BROKER].start()
        try:yield
        finally:await app[BROKER].close()
    app.cleanup_ctx.append(connection)
    async def response(request,name,args):
        result=await request.app[BROKER].call(name,args)
        return web.json_response(result,status=200 if result['ok'] else 422)
    async def home(request):
        return web.Response(text='<!doctype html><title>SocialMediaScraper aiohttp planner</title><h1>Local aiohttp MCP planner</h1><p><a href="https://socialmediascraper.org/">socialmediascraper.org</a> · <a href="https://socialmediascraper.org/docs/">API documentation</a> · <a href="https://socialmediascraper.org/pricing/">Current pricing</a></p><p>Free local planning. Real API data needs customer credentials and prepaid credits. No execution route.</p>',content_type='text/html')
    async def catalog(request):
        q=query(request,{'query','limit'});value=q.get('query','');limit=q.get('limit','5')
        if len(value)>200 or not limit.isascii() or not limit.isdecimal() or not 1<=int(limit)<=25:raise web.HTTPBadRequest()
        return await response(request,'search_operations',{'query':value,'limit':int(limit)})
    async def inspect(request):
        q=query(request,{'operation_id'})
        return await response(request,'inspect_operation',{'operation_id':operation(q.get('operation_id'))})
    async def preview(request):
        if request.content_type!='application/json':raise web.HTTPUnsupportedMediaType()
        try:value=await request.json()
        except (ValueError,UnicodeError):raise web.HTTPBadRequest() from None
        if not isinstance(value,dict) or set(value)!={'operation_id','parameters'} or not isinstance(value['parameters'],dict):raise web.HTTPBadRequest()
        finite(value['parameters'])
        return await response(request,'preview_request',{'operation_id':operation(value['operation_id']),'parameters':value['parameters'],'idempotency_key':'aiohttp-synthetic-preview-001'})
    app.add_routes([web.get('/',home),web.get('/catalog',catalog),web.get('/operation',inspect),web.post('/preview',preview)])
    return app

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    for n in ('node','cli'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--guard',type=Path)
    p.add_argument('--port',type=int,default=8772)
    a=p.parse_args()
    web.run_app(create_app(a.node,a.cli,a.guard),host='127.0.0.1',port=a.port,access_log=None)
