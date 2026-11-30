"""MIT. Native Typer commands over the fixed offline MCP planning adapter."""
from __future__ import annotations
import asyncio,json
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated,Any
import typer
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

app=typer.Typer(no_args_is_help=True,add_completion=False,rich_markup_mode=None,
    pretty_exceptions_show_locals=False,
    help='SocialMediaScraper offline request planning. https://socialmediascraper.org/ — local preview is free; real API data needs customer credentials and prepaid credits.')
STATS:dict[str,Any]={'started':0,'closed':0,'tools':[]}
@dataclass(frozen=True)
class Settings:
    node:Path
    cli:Path
    guard:Path|None

@app.callback()
def configure(ctx:typer.Context,
    node:Annotated[Path,typer.Option(exists=True,dir_okay=False,help='Node executable; Node>=20 required, recorded22.22.3')],
    cli:Annotated[Path,typer.Option(exists=True,dir_okay=False,help='Installed fixed MCP src/cli.js')],
    guard:Annotated[Path|None,typer.Option(exists=True,dir_okay=False,help='Optional local verification-only Node socket guard')]=None,
)->None:
    """Select trusted local executables; no account-key or paid-execution option."""
    ctx.obj=Settings(node,cli,guard)

async def invoke_tool(settings:Settings,name:str,arguments:dict[str,Any])->dict[str,Any]:
    """Own one genuine stdio session per CLI command and close it before output."""
    if name not in {'search_operations','inspect_operation','preview_request'}:
        raise ValueError('Unsupported planning tool')
    args=[str(settings.cli.resolve(strict=True))]
    if settings.guard:args=['--import',str(settings.guard.resolve(strict=True)),*args]
    params=StdioServerParameters(command=str(settings.node.resolve(strict=True)),args=args,env={
        'SOCIALMEDIASCRAPER_ENABLE_PAID_REQUESTS':'false',
        'SOCIALMEDIASCRAPER_PROCESS_BUDGET_USD':'0',
        'SOCIALMEDIASCRAPER_API_KEY':'',
    })
    STATS['started']+=1
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools=sorted(x.name for x in (await session.list_tools()).tools)
            if tools!=['execute_request','inspect_operation','preview_request','search_operations']:
                raise RuntimeError('Unexpected fixed local MCP contract')
            STATS['tools'].append(name)
            wire=(await session.call_tool(name,arguments)).model_dump(mode='json',by_alias=True)
    STATS['closed']+=1
    data=wire.get('structuredContent',wire.get('structured_content'))
    if not isinstance(data,dict):
        chunks=[x['text'] for x in wire.get('content',[]) if x.get('type')=='text']
        if len(chunks)!=1:raise ValueError('Expected one local MCP result')
        data=json.loads(chunks[0])
    return {'ok':not bool(wire.get('isError') or wire.get('is_error')),
            'tool':name,'provider_data_request_sent':False,'data':data}

def emit(ctx:typer.Context,name:str,arguments:dict[str,Any])->None:
    """Print machine-readable JSON; exit2 for a returned MCP input error."""
    try:result=asyncio.run(invoke_tool(ctx.obj,name,arguments))
    except Exception:
        typer.echo('{"ok":false,"error":"local_planner_failed","provider_data_request_sent":false}',err=True)
        raise typer.Exit(1) from None
    typer.echo(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
    if not result['ok']:raise typer.Exit(2)

@app.command()
def catalog(ctx:typer.Context,
    query:Annotated[str,typer.Option(help='Search only the bundled operation catalog')]='',
    limit:Annotated[int,typer.Option(min=1,max=25,help='Maximum local results')]=5,
)->None:
    """Search the historical catalog without a data request."""
    if len(query)>200:raise typer.BadParameter('Query exceeds200characters')
    emit(ctx,'search_operations',{'query':query,'limit':limit})

@app.command()
def inspect(ctx:typer.Context,operation:Annotated[str,typer.Argument(help='Operation ID from catalog')])->None:
    """Read the exact bundled input schema before constructing parameters."""
    if not 1<=len(operation)<=100:raise typer.BadParameter('Operation ID must contain1–100characters')
    emit(ctx,'inspect_operation',{'operation_id':operation})

@app.command()
def preview(ctx:typer.Context,
    operation:Annotated[str,typer.Argument(help='Operation ID inspected first')],
    parameters_file:Annotated[Path,typer.Option(exists=True,dir_okay=False,help='Local JSON object of synthetic parameters; never a secret file')],
)->None:
    """Validate an explicit local parameter object; never execute or paginate."""
    if not 1<=len(operation)<=100:raise typer.BadParameter('Operation ID must contain1–100characters')
    try:
        with parameters_file.open('rb') as stream:raw=stream.read(65537)
        if len(raw)>65536:raise ValueError('Parameter object too large')
        def reject_constant(value:str):raise ValueError('Nonfinite JSON value')
        parameters=json.loads(raw,parse_constant=reject_constant)
        if not isinstance(parameters,dict):raise ValueError('Expected JSON object')
    except (OSError,ValueError):
        raise typer.BadParameter('Parameters must be a readable JSON object up to64KiB; input not echoed') from None
    emit(ctx,'preview_request',{'operation_id':operation,'parameters':parameters,'idempotency_key':'typer-synthetic-preview-001'})

if __name__=='__main__':app()
