"""MIT. Genuine Typer CliRunner and standard subprocess entry-point checks."""
from __future__ import annotations
import argparse,json,os,socket,subprocess,sys,tempfile
from pathlib import Path
os.environ['OTEL_SDK_DISABLED']='true'
socket_attempts=0
def deny(*args,**kwargs):
    global socket_attempts
    socket_attempts+=1
    raise RuntimeError('Network disabled for offline CLI checks')
socket.socket.connect=deny
socket.socket.connect_ex=deny
from typer.testing import CliRunner
from planner_cli import app,STATS

def run(node:Path,cli:Path,guard:Path):
    runner=CliRunner()
    base=['--node',str(node),'--cli',str(cli),'--guard',str(guard)]
    help_result=runner.invoke(app,['--help'])
    assert help_result.exit_code==0,help_result.exception
    assert all(x in help_result.stdout for x in ['catalog','inspect','preview','socialmediascraper.org'])
    assert STATS['started']==0
    result=runner.invoke(app,[*base,'catalog','--limit','1'])
    assert result.exit_code==0,(result.stdout,result.stderr,result.exception)
    catalog=json.loads(result.stdout);assert catalog['data']['total']==197
    result=runner.invoke(app,[*base,'inspect','tiktok_profile'])
    assert result.exit_code==0,(result.stdout,result.stderr,result.exception)
    assert 'handle' in json.loads(result.stdout)['data']['input_schema']['properties']
    fixture=Path(__file__).with_name('synthetic-parameters.json')
    result=runner.invoke(app,[*base,'preview','tiktok_profile','--parameters-file',str(fixture)])
    assert result.exit_code==0,(result.stdout,result.stderr,result.exception)
    assert json.loads(result.stdout)['data']['request_sent'] is False
    result=runner.invoke(app,[*base,'inspect','not_an_operation'])
    assert result.exit_code==2 and json.loads(result.stdout)['ok'] is False
    assert STATS['started']==STATS['closed']==4
    rejected=[]
    for label,args in [('native_limit',[*base,'catalog','--limit','26']),('unknown_execution_command',[*base,'execute_request'])]:
        result=runner.invoke(app,args)
        assert result.exit_code==2,(label,result.stdout,result.stderr,result.exception)
        rejected.append(label)
    with tempfile.TemporaryDirectory(prefix='planner-cli-proof-') as tmp:
        directory=Path(tmp)
        malformed=directory/'malformed.json';malformed.write_text('{SYNTHETIC_NOT_A_REAL_SECRET')
        result=runner.invoke(app,[*base,'preview','tiktok_profile','--parameters-file',str(malformed)])
        assert result.exit_code==2 and 'SYNTHETIC_NOT_A_REAL_SECRET' not in result.output
        rejected.append('malformed_file_without_echo')
        assert STATS['started']==STATS['closed']==4
        # A test-only startup guard is scoped to this one subprocess, never installed globally.
        (directory/'sitecustomize.py').write_text('''import atexit,socket,sys
attempts=0
def deny(*args,**kwargs):
 global attempts
 attempts+=1
 raise RuntimeError("Network disabled for this CLI entry-point check")
socket.socket.connect=deny
socket.socket.connect_ex=deny
atexit.register(lambda:sys.stderr.write(f"planner_python_socket_attempts={attempts}\\n"))
''')
        script=Path(__file__).with_name('planner_cli.py')
        env={'PATH':str(node.parent)+os.pathsep+os.defpath,'PYTHONPATH':str(directory),
             'PYTHONNOUSERSITE':'1','PYTHONDONTWRITEBYTECODE':'1','OTEL_SDK_DISABLED':'true'}
        command=[sys.executable,str(script),*base,'catalog','--limit','1']
        child=subprocess.run(command,cwd=directory,env=env,capture_output=True,text=True,timeout=30)
        assert child.returncode==0,(child.returncode,child.stdout,child.stderr)
        assert json.loads(child.stdout)['data']['total']==197
        assert child.stderr.count('planner_python_socket_attempts=0')==1
        assert child.stderr.count('offline_network_guard_blocked=0')==1
        sys.stderr.write(child.stderr)
    assert STATS['tools']==['search_operations','inspect_operation','preview_request','inspect_operation']
    assert socket_attempts==0
    return {'real_typer_clirunner':True,'help_and_three_commands_present':True,
            'catalog_total':197,'schema_passed':True,'synthetic_preview_request_sent':False,
            'unknown_operation_exit_code':2,'native_and_local_preflight_rejections':rejected,
            'clirunner_mcp_sessions_started':STATS['started'],'clirunner_mcp_sessions_closed':STATS['closed'],
            'clirunner_forwarded_tools':STATS['tools'],'standard_python_cli_subprocess_passed':True,
            'subprocess_mcp_sessions':1,'python_parent_socket_attempts':socket_attempts,
            'python_child_socket_attempts':0,'model_calls':0,'provider_calls':0,'paid_calls':0,
            'execution_tool_called':False,'shell_completion_installed':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--node',type=Path,required=True)
    parser.add_argument('--cli',type=Path,required=True)
    parser.add_argument('--guard',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(run(args.node,args.cli,args.guard),indent=2))
