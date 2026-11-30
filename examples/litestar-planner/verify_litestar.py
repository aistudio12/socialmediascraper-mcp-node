"""MIT. Exercise native Litestar DI/lifespan, real MCP and local HTTP without data calls."""
from __future__ import annotations
import argparse,asyncio,json,os,socket
from pathlib import Path
os.environ['OTEL_SDK_DISABLED']='true'
original_connect=socket.socket.connect
original_connect_ex=socket.socket.connect_ex
allowed=None
external_attempts=loopback_connections=0

def permit(address):
    global external_attempts,loopback_connections
    if isinstance(address,tuple) and address[:2]==allowed:
        loopback_connections+=1
        return
    external_attempts+=1
    raise RuntimeError('External sockets disabled for this local verification')
def connect(sock,address):
    permit(address)
    return original_connect(sock,address)
def connect_ex(sock,address):
    permit(address)
    return original_connect_ex(sock,address)
socket.socket.connect=connect
socket.socket.connect_ex=connect_ex
import httpx,uvicorn
from litestar.testing import AsyncTestClient
from planning_app import create_app

async def check_asgi(node:str,cli:Path,guard:Path):
    app=create_app(node,cli,guard)
    preview={'action':'preview','operation_id':'tiktok_profile','parameters':{'handle':'example_creator'},'idempotency_key':'litestar-synthetic-001'}
    async with AsyncTestClient(app=app) as client:
        assert (await client.get('/health')).status_code==200
        search=await client.post('/plan',json={'action':'search','limit':1})
        assert search.status_code==200 and search.json()['data']['total']==197
        inspect=await client.post('/plan',json={'action':'inspect','operation_id':'tiktok_profile'})
        assert inspect.status_code==200 and 'handle' in inspect.json()['data']['input_schema']['properties']
        result=await client.post('/plan',json=preview)
        assert result.status_code==200 and result.json()['data']['request_sent'] is False
        nested=await client.post('/plan',json={**preview,'parameters':{'unexpected_field':True}})
        assert nested.status_code==422
        planner=app.state.planner
        assert len(planner.forwarded)==4
        credential=await client.post('/plan',json={**preview,'api_key':'SYNTHETIC_NOT_A_REAL_SECRET'})
        assert credential.status_code==400 and 'SYNTHETIC_NOT_A_REAL_SECRET' not in credential.text
        denied=await client.post('/plan',json={'action':'execute_request'})
        strict=await client.post('/plan',json={'action':'search','limit':'5'})
        malformed=await client.post('/plan',content='{',headers={'content-type':'application/json'})
        oversized=await client.post('/plan',content='x'*17000,headers={'content-type':'application/json'})
        media=await client.post('/plan',content='{}',headers={'content-type':'text/plain'})
        execute=await client.post('/execute',json={})
        assert [x.status_code for x in [denied,strict,malformed,oversized,media,execute]]==[400,400,400,413,415,404]
        assert len(planner.forwarded)==4
        concurrent=await asyncio.gather(*(client.post('/plan',json={'action':'search','limit':1}) for _ in range(3)))
        assert all(x.status_code==200 for x in concurrent)
        assert planner.max_in_flight==1 and len(planner.forwarded)==7
        assert planner.dependency_resolutions>=7
    assert planner.closed and app.state.stdio_context_closed
    assert external_attempts==0
    return {'catalog_total':197,'schema_passed':True,'synthetic_preview_request_sent':False,
            'nested_mcp_error_http':422,'credential_error_no_echo_http':400,
            'invalid_action_strict_type_malformed_http':[400,400,400],
            'body_limit_http':413,'content_type_http':415,'execute_route_http':404,
            'concurrent_requests':3,'max_mcp_in_flight':1,'forwarded_tools':planner.forwarded,
            'native_di_resolutions':planner.dependency_resolutions,'lifespan_stdio_context_closed':True}

async def check_http(node:str,cli:Path,guard:Path):
    global allowed
    sock=socket.socket();sock.bind(('127.0.0.1',0));sock.listen(32);sock.setblocking(False)
    allowed=('127.0.0.1',sock.getsockname()[1]);base=f'http://127.0.0.1:{allowed[1]}'
    app=create_app(node,cli,guard)
    server=uvicorn.Server(uvicorn.Config(app,log_level='warning',access_log=False,loop='asyncio',http='h11'))
    task=asyncio.create_task(server.serve(sockets=[sock]));statuses=[]
    try:
        async with asyncio.timeout(10):
            while not server.started:
                if task.done():await task
                await asyncio.sleep(0.01)
        async with httpx.AsyncClient(base_url=base,timeout=20,trust_env=False) as client:
            health=await client.get('/health');statuses.append(health.status_code)
            search=await client.post('/plan',json={'action':'search','limit':1});statuses.append(search.status_code)
            assert search.json()['data']['total']==197
            preview={'action':'preview','operation_id':'tiktok_profile','parameters':{'handle':'example_creator'},'idempotency_key':'litestar-http-synthetic-001'}
            result=await client.post('/plan',json=preview);statuses.append(result.status_code)
            assert result.json()['data']['request_sent'] is False
            invalid=await client.post('/plan',json={**preview,'parameters':{'unexpected_field':True}});statuses.append(invalid.status_code)
            absent=await client.post('/execute',json={});statuses.append(absent.status_code)
            assert statuses==[200,200,200,422,404],statuses
    finally:
        server.should_exit=True
        await asyncio.wait_for(task,10)
        sock.close();allowed=None
    planner=app.state.planner
    assert planner.closed and app.state.stdio_context_closed
    assert external_attempts==0
    return {'actual_uvicorn_loopback_http':True,'statuses':statuses,
            'forwarded_tools':planner.forwarded,'lifespan_stdio_context_closed':True}

async def run(node,cli,guard):
    asgi=await check_asgi(node,cli,guard)
    http=await check_http(node,cli,guard)
    return {'asgi':asgi,'http':http,'mcp_lifespan_sessions_opened_and_closed':2,
            'python_external_socket_attempts':external_attempts,
            'python_allowed_loopback_connections':loopback_connections,
            'model_calls':0,'provider_calls':0,'paid_calls':0,'execution_tool_called':False,
            'public_hosted_service':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node',required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(args.node,args.cli,args.guard),90)),indent=2))
