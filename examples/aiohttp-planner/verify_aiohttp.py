"""MIT. Genuine aiohttp loopback HTTP and same-task MCP cleanup checks."""
import asyncio,json,socket,argparse
from pathlib import Path
import aiohttp
from aiohttp import web
from planning_app import create_app,BROKER
original_connect=socket.socket.connect
original_connect_ex=socket.socket.connect_ex
allowed_ports=set();allowed_connections=[];external_attempts=[]
def checked(original,sock,address):
    if isinstance(address,tuple) and address[0]=='127.0.0.1' and address[1] in allowed_ports:
        allowed_connections.append(address);return original(sock,address)
    external_attempts.append(str(address));raise AssertionError('Only test listener connections are allowed')
socket.socket.connect=lambda sock,address:checked(original_connect,sock,address)
socket.socket.connect_ex=lambda sock,address:checked(original_connect_ex,sock,address)

async def main(args):
    app=create_app(args.node,args.cli,args.guard)
    runner=web.AppRunner(app,access_log=None)
    await runner.setup()
    broker=app[BROKER]
    assert broker.stats['started']==1 and broker.stats['closed']==0
    site=web.TCPSite(runner,'127.0.0.1',0)
    await site.start()
    port=next(a[1] for a in runner.addresses if a[0]=='127.0.0.1')
    allowed_ports.add(port);base=f'http://127.0.0.1:{port}'
    statuses=[]
    async with aiohttp.ClientSession(trust_env=False,connector=aiohttp.TCPConnector(family=socket.AF_INET,limit=4)) as client:
        async def get(path,status=200):
            async with client.get(base+path) as response:
                assert response.status==status,(path,response.status)
                return await response.json()
        async def post(value,status=200):
            async with client.post(base+'/preview',json=value) as response:
                assert response.status==status,response.status
                return await response.json()
        async with client.get(base+'/') as home:
            assert home.status==200 and 'href="https://socialmediascraper.org/"' in await home.text()
        assert len(broker.stats['calls'])==0
        assert (await get('/catalog'))['data']['total']==197
        assert (await get('/catalog?query=tiktok&limit=5'))['data']['total']==28
        assert (await get('/operation?operation_id=tiktok_profile'))['ok']
        preview=await post({'operation_id':'tiktok_profile','parameters':{'handle':'synthetic_example'}})
        assert preview['ok'] and preview['data']['request_sent'] is False
        assert not (await post({'operation_id':'tiktok_profile','parameters':{'handle':'synthetic_example','invented_parameter':True}},422))['ok']
        assert not (await get('/operation?operation_id=unknown_operation_123',422))['ok']
        concurrent=await asyncio.gather(*(post({'operation_id':'tiktok_profile','parameters':{'handle':f'synthetic_example_{i}'}}) for i in range(3)))
        assert all(r['ok'] and r['data']['request_sent'] is False for r in concurrent)
        assert len(broker.stats['calls'])==9
        for path,expected in [('/catalog?limit=26',400),('/catalog?limit=1&limit=2',400),('/catalog?extra=synthetic_not_secret',400),('/operation',400),('/execute_request',404)]:
            result=await get(path,expected);assert result['ok'] is False;statuses.append(expected)
        for body,ctype,expected in [('{bad json','application/json',400),('{"operation_id":"tiktok_profile","parameters":[]}','application/json',400),('{"operation_id":"tiktok_profile","parameters":{"x":1e999}}','application/json',400),('{}','text/plain',415)]:
            async with client.post(base+'/preview',data=body,headers={'content-type':ctype}) as response:
                assert response.status==expected,(response.status,expected);assert not (await response.json())['ok'];statuses.append(response.status)
        async def oversized_chunks():
            yield b'{"padding":"'+b'x'*4000
            yield b'x'*5000+b'"}'
        async with client.post(base+'/preview',data=oversized_chunks(),headers={'content-type':'application/json'}) as response:
            assert response.status==413,response.status
            assert response.request_info.headers.get('content-length') is None
            assert not (await response.json())['ok'];statuses.append(response.status)
        assert len(broker.stats['calls'])==9 and broker.stats['max_parallel']==1 and broker.stats['active']==0
    await runner.cleanup()
    assert broker.stats['closed']==1 and broker.stats['same_owner_task']
    assert not external_attempts
    assert len(allowed_connections)>=1
    print(json.dumps({'aiohttpVersion':aiohttp.__version__,'actualLoopbackHttp':True,'pythonAllowedLoopbackConnections':len(allowed_connections),'pythonExternalSocketAttempts':len(external_attempts),'mcp':broker.stats,'threeConcurrentHttpPreviewsPassed':True,'invalidHttpStatuses':statuses,'unknownLengthChunkedBody413':True,'runnerCleanupCompleted':True,'providerCalls':0,'modelCalls':0,'paidCalls':0}))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('node','cli','guard'):p.add_argument('--'+name,type=Path,required=True)
    asyncio.run(main(p.parse_args()))
