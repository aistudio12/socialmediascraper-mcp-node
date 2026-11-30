"""MIT. Check the actual planner's Pydantic input boundary without MCP/model calls."""
from __future__ import annotations
import argparse,asyncio,json,socket
from pathlib import Path
from importlib.metadata import version

socket_attempts=0
def deny_socket(*args,**kwargs):
    global socket_attempts
    socket_attempts+=1
    raise RuntimeError('Network is disabled for this input-only verification')
socket.socket.connect=deny_socket
socket.socket.connect_ex=deny_socket
from pydantic import ValidationError
from planning_service import Input,PlanningExecutor

async def main(node:str,cli:Path):
    assert version('pydantic')=='2.14.4','This recorded probe is pinned to Pydantic 2.14.4'
    accepted={
        'search':{'action':'search','query':'','limit':1},
        'inspect':{'action':'inspect','operation_id':'tiktok_profile'},
        'preview':{'action':'preview','operation_id':'tiktok_profile','parameters':{'handle':'example_creator'},'idempotency_key':'synthetic-pydantic-001'},
    }
    for action,payload in accepted.items():assert Input.validate_json(json.dumps(payload)).action==action
    coerced=Input.validate_json('{"action":"search","limit":"5"}')
    assert coerced.limit==5 and type(coerced.limit) is int
    try:Input.validate_json('{"action":"search","limit":"5"}',strict=True)
    except ValidationError as error:assert error.errors(include_input=False)[0]['type']=='int_type'
    else:raise AssertionError('Strict per-call validation unexpectedly accepted numeric text')
    nested={**accepted['preview'],'parameters':{'unexpected_field':'synthetic'}}
    parsed=Input.validate_json(json.dumps(nested))
    assert parsed.parameters==nested['parameters']
    rejected=[]
    cases=[
        ('unknown_action',json.dumps({'action':'execute_request'}),'union_tag_invalid'),
        ('extra_credential',json.dumps({'action':'search','api_key':'SYNTHETIC_NOT_A_REAL_SECRET'}),'extra_forbidden'),
        ('limit_too_large',json.dumps({'action':'search','limit':26}),'less_than_equal'),
        ('query_too_long',json.dumps({'action':'search','query':'x'*201}),'string_too_long'),
        ('missing_operation',json.dumps({'action':'inspect'}),'missing'),
        ('malformed_json','{','json_invalid'),
    ]
    for label,text,expected in cases:
        try:Input.validate_json(text)
        except ValidationError as error:
            # Do not serialize raw input values, which may include credentials.
            assert expected in {x['type'] for x in error.errors(include_input=False)}
            rejected.append(label)
        else:raise AssertionError(label)
    executor=PlanningExecutor(node,cli)
    service_cases=[cases[0][1],cases[1][1],'{','x'*8193]
    for text in service_cases:
        output=await executor.plan(text)
        assert output=={'ok':False,'error':{'code':'invalid_input'},'provider_data_request_sent':False}
        assert 'SYNTHETIC_NOT_A_REAL_SECRET' not in json.dumps(output)
    assert executor.sessions_started==executor.sessions_closed==0
    assert executor.forwarded_calls==[]
    assert socket_attempts==0
    print(json.dumps({
        'pydantic':version('pydantic'),'accepted_actions':list(accepted),
        'default_numeric_string_coercion':True,'strict_per_call_rejected_numeric_string':True,
        'nested_parameters_remain_untyped':True,'rejected_cases':rejected,
        'generic_service_rejections_without_echo':len(service_cases),
        'mcp_sessions_started':executor.sessions_started,'forwarded_tools':executor.forwarded_calls,
        'python_socket_attempts':socket_attempts,'model_calls':0,'provider_calls':0,'paid_calls':0,
        'scope':'Input-only checks; the separate full A2A/MCP verifier covers actual nested MCP rejection.'
    },indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node',required=True)
    parser.add_argument('--cli',type=Path,required=True)
    args=parser.parse_args()
    asyncio.run(main(args.node,args.cli))
