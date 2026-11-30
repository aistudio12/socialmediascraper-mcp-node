"""MIT. Genuine local A2A client/server HTTP and MCP stdio interoperability check."""
from __future__ import annotations
import argparse,asyncio,json,os,socket
from pathlib import Path
os.environ['OTEL_SDK_DISABLED']='true'
os.environ['OTEL_TRACES_EXPORTER']='none'
os.environ['OTEL_METRICS_EXPORTER']='none'
original_connect=socket.socket.connect
original_connect_ex=socket.socket.connect_ex
allowed=None
external_attempts=loopback_connections=0

def permit(address):
    global external_attempts,loopback_connections
    if isinstance(address,tuple) and address[:2]==allowed:
        loopback_connections+=1;return
    external_attempts+=1;raise RuntimeError('External sockets disabled for local A2A verification')
def connect(sock,address):permit(address);return original_connect(sock,address)
def connect_ex(sock,address):permit(address);return original_connect_ex(sock,address)
socket.socket.connect=connect
socket.socket.connect_ex=connect_ex
import httpx,uvicorn
from a2a.client import A2ACardResolver,ClientConfig,create_client
from a2a.helpers import new_text_message,get_message_text
from a2a.types import Role,SendMessageRequest
from planning_service import create_app

async def run(node,cli,guard):
    global allowed
    sock=socket.socket();sock.bind(('127.0.0.1',0));sock.listen(32);sock.setblocking(False)
    allowed=('127.0.0.1',sock.getsockname()[1]);base=f'http://127.0.0.1:{allowed[1]}'
    app=create_app(base,node,cli,guard)
    server=uvicorn.Server(uvicorn.Config(app,log_level='warning',access_log=False,loop='asyncio',http='h11'))
    task=asyncio.create_task(server.serve(sockets=[sock]))
    statuses=[]
    async def record(response):statuses.append(response.status_code)
    try:
        async with asyncio.timeout(10):
            while not server.started:
                if task.done():await task
                await asyncio.sleep(0.01)
        async with httpx.AsyncClient(timeout=20,trust_env=False,event_hooks={'response':[record]}) as http:
            card=await A2ACardResolver(httpx_client=http,base_url=base).get_agent_card()
            assert card.supported_interfaces[0].url==base
            assert card.supported_interfaces[0].protocol_binding=='JSONRPC'
            assert card.supported_interfaces[0].protocol_version=='1.0'
            assert not card.capabilities.streaming and not card.capabilities.push_notifications
            assert card.documentation_url=='https://socialmediascraper.org/docs/'
            assert {x.id for x in card.skills}=={'search','inspect','preview'}
            client=await create_client(agent=card,client_config=ClientConfig(streaming=False,httpx_client=http,supported_protocol_bindings=['JSONRPC']))
            async def send(payload):
                text=payload if isinstance(payload,str) else json.dumps(payload)
                request=SendMessageRequest(message=new_text_message(text,role=Role.ROLE_USER))
                values=[]
                async for event in client.send_message(request):
                    assert event.HasField('message');values.append(json.loads(get_message_text(event.message)))
                assert len(values)==1
                return values[0]
            try:
                catalog=await send({'action':'search','query':'','limit':1})
                assert catalog['ok'] and catalog['data']['total']==197
                schema=await send({'action':'inspect','operation_id':'tiktok_profile'})
                assert schema['ok'] and 'handle' in schema['data']['input_schema']['properties']
                payload={'action':'preview','operation_id':'tiktok_profile','parameters':{'handle':'example_creator'},'idempotency_key':'a2a-synthetic-001'}
                preview=await send(payload)
                assert preview['ok'] and preview['data']['request_sent'] is False
                bad=await send({**payload,'parameters':{'handle':'example_creator','unexpected_field':True}})
                assert not bad['ok'] and bad['data'].get('error')
                forwarded=len(app.state.planner.forwarded_calls)
                denied=await send({'action':'execute_request'})
                credential=await send({**payload,'api_key':'SYNTHETIC_NOT_A_REAL_SECRET'})
                malformed=await send('{invalid JSON')
                oversized=await send('x'*9000)
                for value in [denied,credential,malformed,oversized]:
                    assert not value['ok'] and value['error']['code']=='invalid_input'
                    assert value['provider_data_request_sent'] is False
                assert 'SYNTHETIC_NOT_A_REAL_SECRET' not in json.dumps(credential)
                assert len(app.state.planner.forwarded_calls)==forwarded==4
            finally:await client.close()
        planner=app.state.planner
        assert planner.sessions_started==planner.sessions_closed==4
        assert planner.in_flight==0 and external_attempts==0
        assert all(x==200 for x in statuses) and len(statuses)==9,statuses
        return {'binding':'A2A JSONRPC1.0','agent_card_from_real_http':True,'card_skills':['search','inspect','preview'],'a2a_http_response_statuses':statuses,'real_mcp_sessions_started':planner.sessions_started,'real_mcp_sessions_closed':planner.sessions_closed,'forwarded_tools':planner.forwarded_calls,'catalog_total':catalog['data']['total'],'schema_passed':True,'synthetic_preview_request_sent':False,'mcp_input_error_observed':True,'invalid_execute_action_not_forwarded':True,'extra_credential_field_rejected_without_echo':True,'malformed_and_oversized_message_rejected':True,'business_errors_are_messages_not_jsonrpc_failure':True,'python_external_socket_attempts':external_attempts,'python_allowed_loopback_connections':loopback_connections,'model_calls':0,'provider_calls':0,'paid_calls':0,'execution_tool_called':False,'public_hosted_service':False,'streaming_or_durable_tasks_tested':False}
    finally:
        server.should_exit=True
        await asyncio.wait_for(task,10)
        sock.close();allowed=None

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--node',required=True);p.add_argument('--cli',required=True,type=Path);p.add_argument('--guard',required=True,type=Path)
    a=p.parse_args();print(json.dumps(asyncio.run(asyncio.wait_for(run(a.node,a.cli,a.guard),90)),indent=2))
