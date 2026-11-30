"""MIT. Real ASGI + Uvicorn loopback tests; never permit external sockets."""
from __future__ import annotations
import argparse
import asyncio
import json
import os
from pathlib import Path
import socket
import sys

os.environ['OTEL_SDK_DISABLED'] = 'true'
os.environ['OTEL_TRACES_EXPORTER'] = 'none'
os.environ['OTEL_METRICS_EXPORTER'] = 'none'
os.environ['FASTAPI_OTEL_AUTO_CONFIGURE'] = 'false'
original_connect = socket.socket.connect
original_connect_ex = socket.socket.connect_ex
allowed_address = None
external_attempts = 0
loopback_connections = 0

def permit(address):
    global external_attempts, loopback_connections
    if isinstance(address, tuple) and address[:2] == allowed_address:
        loopback_connections += 1
        return
    external_attempts += 1
    raise RuntimeError('External sockets disabled for offline planning API verification')

def connect(sock, address):
    permit(address)
    return original_connect(sock, address)

def connect_ex(sock, address):
    permit(address)
    return original_connect_ex(sock, address)

socket.socket.connect = connect
socket.socket.connect_ex = connect_ex
import httpx
import uvicorn
from offline_api import create_app

async def checks(client):
    catalog = await client.get('/operations', params={'limit': 1})
    assert catalog.status_code == 200 and catalog.json()['total'] == 197
    assert catalog.json()['request_sent'] is False
    schema = await client.get('/operations/tiktok_profile')
    assert schema.status_code == 200 and 'handle' in schema.json()['input_schema']['properties']
    body = {'operation_id': 'tiktok_profile', 'parameters': {'handle': 'example_creator'}, 'idempotency_key': 'fastapi-synthetic-001'}
    preview = await client.post('/preview', json=body)
    assert preview.status_code == 200 and preview.json()['request_sent'] is False
    invalid = await client.post('/preview', json={**body,'parameters':{'handle':'example_creator','unexpected_field':True}})
    assert invalid.status_code == 422 and invalid.json()['detail']['code'] == 'mcp_input_error'
    extra = await client.post('/preview', json={**body,'api_key':'SYNTHETIC_NOT_A_REAL_SECRET'})
    assert extra.status_code == 422 and extra.json()['detail']['code'] == 'http_input_error'
    assert 'SYNTHETIC_NOT_A_REAL_SECRET' not in extra.text
    assert (await client.get('/operations',params={'limit':99})).status_code == 422
    assert (await client.post('/execute',json=body)).status_code == 404
    large = await client.post('/preview',json={**body,'parameters':{'handle':'x'*40000}})
    assert large.status_code == 413
    async def chunks():
        yield b'{"operation_id":"tiktok_profile","parameters":{"handle":"'+b'x'*17000
        yield b'x'*17000+b'"}}'
    chunked = await client.post('/preview',content=chunks(),headers={'content-type':'application/json'})
    assert chunked.status_code == 413
    doc = await client.get('/openapi.json')
    assert doc.status_code == 200
    spec = doc.json()
    assert set(spec['paths']) == {'/operations','/operations/{operation_id}','/preview'}
    assert spec['externalDocs']['url'] == 'https://socialmediascraper.org/docs/'
    assert 'https://socialmediascraper.org/' in spec['info']['description']
    concurrent = await asyncio.gather(client.get('/operations?limit=1'),client.get('/operations/tiktok_profile'),client.post('/preview',json=body))
    assert all(x.status_code == 200 for x in concurrent)
    return {'catalog':200,'schema':200,'synthetic_preview':200,'mcp_invalid_input':422,'extra_credential_field':422,'invalid_limit':422,'execution_route':404,'content_length_body_limit':413,'streamed_body_limit':413,'openapi':200,'concurrent_planning_requests':3}

async def run(node, cli, guard):
    global allowed_address
    app = create_app(node, cli, guard)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url='http://asgi-test',trust_env=False) as client:
            asgi = await checks(client)
    assert external_attempts == 0 and loopback_connections == 0
    assert app.state.session is None and app.state.sessions_closed == 1
    sock = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
    sock.bind(('127.0.0.1',0));sock.listen(32);sock.setblocking(False)
    allowed_address = ('127.0.0.1',sock.getsockname()[1])
    server = uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=allowed_address[1],log_level='warning',access_log=False,loop='asyncio',http='h11',lifespan='on'))
    task = asyncio.create_task(server.serve(sockets=[sock]))
    try:
        async with asyncio.timeout(10):
            while not server.started:
                if task.done():await task
                await asyncio.sleep(0.01)
        async with httpx.AsyncClient(base_url=f'http://127.0.0.1:{allowed_address[1]}',trust_env=False) as client:
            http = await checks(client)
    finally:
        server.should_exit = True
        await asyncio.wait_for(task,10)
        sock.close()
        allowed_address = None
    assert external_attempts == 0
    assert app.state.session is None and app.state.sessions_started == app.state.sessions_closed == 2
    assert app.state.max_in_flight == 1 and app.state.in_flight == 0
    return {'asgi':asgi,'real_uvicorn_loopback_http':http,'advertised_mcp_tools':app.state.advertised_tools,'native_dependency_max_concurrency_observed':app.state.max_in_flight,'mcp_sessions_started':app.state.sessions_started,'mcp_sessions_closed':app.state.sessions_closed,'python_external_socket_attempts':external_attempts,'python_allowed_loopback_connections':loopback_connections,'provider_calls':0,'paid_calls':0,'model_calls':0,'execution_tool_called':False,'hosted_service_deployed':False}

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node',required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(args.node,args.cli,args.guard),60)),indent=2))
