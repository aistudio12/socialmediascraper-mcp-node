"""MIT. A Textual terminal interface for three offline MCP planning tools."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from textual.app import App,ComposeResult
from textual.containers import Horizontal,Vertical
from textual.widgets import Button,Footer,Header,Input,Link,Static,TextArea

class PlanningApp(App[None]):
    """Keep keys and paid execution out of this local planning UI."""
    TITLE='SocialMediaScraper offline request planner'
    BINDINGS=[('ctrl+q','quit','Quit')]
    CSS='''
    #panel { padding: 0 2; }
    #website { height: 1; margin-bottom: 1; }
    Input { margin-bottom: 1; }
    #buttons { height: 3; }
    Button { margin-right: 1; }
    #status { height: 2; }
    #output { height: 1fr; }
    '''
    def __init__(self,node:str,cli:Path,guard:Path|None=None):
        super().__init__()
        args=[str(cli.resolve(strict=True))]
        if guard:args=['--import',str(guard.resolve(strict=True)),*args]
        self.params=StdioServerParameters(command=node,args=args,env={
            'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false',
            'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0',
            'SOCIALMEDIASCRAPER_API_KEY':'',
        })
        self.sessions_started=self.sessions_closed=0
        self.forwarded:list[str]=[]
        self.completed=0
        self.busy=False
    def compose(self)->ComposeResult:
        yield Header()
        with Vertical(id='panel'):
            yield Link('Official website: socialmediascraper.org',url='https://socialmediascraper.org/',id='website')
            yield Static('Free local planning only. Real API data needs your own key and prepaid credits. Do not enter secrets here.')
            yield Input(placeholder='Catalog query (search only)',id='query',max_length=200)
            yield Input(value='tiktok_profile',placeholder='Operation ID',id='operation',max_length=100)
            yield Input(value='example_creator',placeholder='Synthetic profile handle (preview only)',id='handle',max_length=200)
            with Horizontal(id='buttons'):
                yield Button('Search catalog',id='search',variant='primary')
                yield Button('Inspect schema',id='inspect')
                yield Button('Preview request',id='preview')
            yield Static('No provider request has been sent.',id='status')
            yield TextArea('',read_only=True,show_cursor=False,id='output')
        yield Footer()
    async def on_button_pressed(self,event:Button.Pressed)->None:
        """Use fixed tool names, and own/close each real stdio session here."""
        action=event.button.id
        if self.busy or action not in {'search','inspect','preview'}:return
        self.busy=True
        for button in self.query(Button):button.disabled=True
        status=self.query_one('#status',Static)
        status.update('Reading the local MCP adapter; paid execution stays disabled.')
        operation=self.query_one('#operation',Input).value.strip()
        if action=='search':
            name='search_operations';args={'query':self.query_one('#query',Input).value,'limit':5}
        elif action=='inspect':name='inspect_operation';args={'operation_id':operation}
        else:
            name='preview_request'
            args={'operation_id':operation,'parameters':{'handle':self.query_one('#handle',Input).value},
                  'idempotency_key':f'textual-synthetic-{self.completed+1:03d}'}
        try:
            self.sessions_started+=1
            async with stdio_client(self.params) as (read,write):
                async with ClientSession(read,write) as session:
                    await session.initialize()
                    names=sorted(x.name for x in (await session.list_tools()).tools)
                    if names!=['execute_request','inspect_operation','preview_request','search_operations']:
                        raise RuntimeError('Unexpected fixed local MCP contract')
                    self.forwarded.append(name)
                    wire=(await session.call_tool(name,args)).model_dump(mode='json',by_alias=True)
            self.sessions_closed+=1
            data=wire.get('structuredContent',wire.get('structured_content'))
            if not isinstance(data,dict):
                texts=[x['text'] for x in wire.get('content',[]) if x.get('type')=='text']
                if len(texts)!=1:raise ValueError('Expected one MCP JSON result')
                data=json.loads(texts[0])
            error=bool(wire.get('isError') or wire.get('is_error'))
            result={'ok':not error,'tool':name,'provider_data_request_sent':False,'data':data}
            self.query_one('#output',TextArea).load_text(json.dumps(result,indent=2,ensure_ascii=False))
            status.update('Local validation error; no data request sent.' if error else 'Local planning complete; no data request sent.')
        except Exception:
            # Avoid dumping arbitrary exception values into the display.
            self.query_one('#output',TextArea).load_text(json.dumps({'ok':False,'error':'local_planner_failed','provider_data_request_sent':False}))
            status.update('Local adapter failed. Check installation; no automatic retry or paid request.')
        finally:
            self.completed+=1
            self.busy=False
            for button in self.query(Button):button.disabled=False

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node',required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path)
    args=parser.parse_args()
    PlanningApp(args.node,args.cli,args.guard).run()
