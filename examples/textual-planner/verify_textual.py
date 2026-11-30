"""MIT. Drive actual Textual widgets with Pilot and genuine local MCP calls."""
from __future__ import annotations
import argparse,asyncio,json,os,socket
from pathlib import Path
os.environ['OTEL_SDK_DISABLED']='true'
socket_attempts=0
def deny(*args,**kwargs):
    global socket_attempts
    socket_attempts+=1
    raise RuntimeError('Network disabled for this headless local UI check')
socket.socket.connect=deny
socket.socket.connect_ex=deny
from textual.widgets import Button,Input,Link,TextArea
from planning_tui import PlanningApp

async def run(node:str,cli:Path,guard:Path):
    app=PlanningApp(node,cli,guard)
    async with app.run_test(size=(120,40)) as pilot:
        assert {x.id for x in app.query(Button)}=={'search','inspect','preview'}
        assert app.query_one('#website',Link).url=='https://socialmediascraper.org/'
        assert app.query_one('#output',TextArea).read_only
        async def click_and_read(selector):
            before=app.completed
            assert await pilot.click(selector)
            async with asyncio.timeout(20):
                while app.completed==before:await pilot.pause()
            assert not app.busy
            assert all(not x.disabled for x in app.query(Button))
            return json.loads(app.query_one('#output',TextArea).text)
        catalog=await click_and_read('#search')
        assert catalog['ok'] and catalog['data']['total']==197
        assert await pilot.click('#query')
        await pilot.press('t','i','k','t','o','k')
        assert app.query_one('#query',Input).value=='tiktok'
        filtered=await click_and_read('#search')
        assert filtered['ok'] and filtered['data']['total']>0
        schema=await click_and_read('#inspect')
        assert schema['ok'] and 'handle' in schema['data']['input_schema']['properties']
        preview=await click_and_read('#preview')
        assert preview['ok'] and preview['data']['request_sent'] is False
        assert await pilot.click('#operation')
        await pilot.press('home','shift+end','backspace')
        await pilot.press(*'not_an_operation')
        assert app.query_one('#operation',Input).value=='not_an_operation'
        invalid=await click_and_read('#inspect')
        assert not invalid['ok'] and invalid['data'].get('error')
        assert all(x['provider_data_request_sent'] is False for x in [catalog,filtered,schema,preview,invalid])
        assert app.sessions_started==app.sessions_closed==5
        assert app.forwarded==['search_operations','search_operations','inspect_operation','preview_request','inspect_operation']
    assert socket_attempts==0
    return {'actual_textual_run_test':True,'headless_size':[120,40],
            'native_pilot_button_clicks':5,'native_pilot_input_clicks':2,
            'keyboard_query_and_operation_changes':True,'output_read_from_real_textarea':True,
            'output_read_only':True,'only_three_planning_buttons':True,
            'website_link_target_checked_not_opened':True,
            'catalog_total':197,'filtered_search_passed':True,'schema_passed':True,
            'synthetic_preview_request_sent':False,'invalid_operation_displayed_error':True,
            'sessions_started':app.sessions_started,'sessions_closed':app.sessions_closed,
            'forwarded_tools':app.forwarded,'python_socket_attempts':socket_attempts,
            'model_calls':0,'provider_calls':0,'paid_calls':0,'execution_tool_called':False,
            'interactive_terminal_or_desktop_tested':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node',required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(asyncio.run(asyncio.wait_for(run(args.node,args.cli,args.guard),90)),indent=2))
