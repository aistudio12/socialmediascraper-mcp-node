"""MIT. Run the actual finite scheduler CLI with socket guards; no mocked jobs."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--node', required=True)
parser.add_argument('--cli', required=True)
args = parser.parse_args()
bootstrap = '''import socket,runpy,sys,atexit
count=0
def deny(*a,**k):
 global count
 count+=1
 raise RuntimeError('Network disabled in scheduler planning check')
socket.socket.connect=deny
socket.socket.connect_ex=deny
atexit.register(lambda: sys.stderr.write('python_network_attempts='+str(count)+'\\n'))
script=sys.argv.pop(1)
runpy.run_path(script,run_name='__main__')
'''
env = {'PATH': str(Path(args.node).parent) + ':/usr/bin:/bin', 'PYTHONDONTWRITEBYTECODE': '1', 'OTEL_SDK_DISABLED': 'true', 'OTEL_TRACES_EXPORTER': 'none', 'OTEL_METRICS_EXPORTER': 'none'}
# Only the test may add our isolated two-wheel target; no user/global Python config.
if os.environ.get('SMS_TEST_DEPS'): env['PYTHONPATH'] = os.environ['SMS_TEST_DEPS']
command = [sys.executable, '-c', bootstrap, str(base / 'planner_jobs.py'), '--node', args.node, '--cli', args.cli, '--guard', str(base / 'deny_network.mjs')]
run = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
assert run.returncode == 0, run.stderr
result = json.loads(run.stdout)
events = {event['job_id']: event for event in result['events']}
assert events['synthetic-preview']['event'] == 'executed'
assert events['synthetic-preview']['result']['results'][0]['data']['total'] == 197
assert events['synthetic-preview']['result']['results'][-1]['data']['request_sent'] is False
assert events['synthetic-rejection']['event'] == 'error'
assert events['synthetic-rejection']['exception_type'] == 'PlanningRejected'
assert result['remaining_jobs'] == 0 and result['shutdown_event_observed']
assert result['mcp_stats']['started'] == result['mcp_stats']['closed'] == 2
assert len(result['mcp_stats']['tools']) == 4
assert run.stderr.count('offline_network_guard_blocked=0') == 2
assert run.stderr.count('offline_network_guard_blocked=') == 2
assert 'python_network_attempts=0' in run.stderr
assert not result['persistent_or_recurring']
print(json.dumps({'actualCLI': True, 'actualScheduler': True, 'result': result, 'pythonNetworkAttempts': 0, 'nodeGuardCounts': [0, 0], 'expectedRejectedJobLogged': 'PlanningRejected' in run.stderr, 'providerCalls': 0, 'modelCalls': 0, 'paidCalls': 0}))
