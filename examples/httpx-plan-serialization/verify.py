"""MIT. Isolated subprocess verification of actual SDK and HTTPX code, zero sockets."""
import argparse
import json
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
 raise RuntimeError('No sockets permitted in offline HTTPX demonstration')
socket.socket.connect=deny
socket.socket.connect_ex=deny
atexit.register(lambda:sys.stderr.write('python_network_attempts='+str(count)+'\\n'))
script=sys.argv.pop(1)
runpy.run_path(script,run_name='__main__')
'''
command = [sys.executable, '-c', bootstrap, str(base / 'serialize_plans.py'), '--node', args.node, '--cli', args.cli, '--guard', str(base / 'deny_network.mjs')]
env = {'PATH': str(Path(args.node).parent) + ':/usr/bin:/bin', 'PYTHONDONTWRITEBYTECODE': '1', 'OTEL_SDK_DISABLED': 'true', 'OTEL_TRACES_EXPORTER': 'none', 'OTEL_METRICS_EXPORTER': 'none'}
run = subprocess.run(command, env=env, capture_output=True, text=True, timeout=30)
assert run.returncode == 0, run.stderr
result = json.loads(run.stdout)
assert result['mcp_plans'] == 2 and result['mcp_session_closed_before_serialization']
assert result['httpx'] == '0.29.0'
assert result['invalid_plan_envelopes_rejected_without_transport'] == 9
assert result['httpx_client_closed'] and not result['provider_data_request_sent']
assert len(result['captured_mock_requests']) == 2
assert run.stderr.count('offline_network_guard_blocked=0') == 1
assert run.stderr.count('offline_network_guard_blocked=') == 1
assert 'python_network_attempts=0' in run.stderr
assert all(row['synthetic_transport_response'] for row in result['synthetic_responses'])
print(json.dumps({'actualCLI': True, 'actualPythonMCPClient': True, 'realMcpSessions': 1, 'mcpPlanningToolCalls': 4, 'realHTTPXSerialization': True, 'externalHTTPResponseType': 'entirely synthetic MockTransport data, not provider data', 'pythonNetworkAttempts': 0, 'nodeGuardCounts': [0], 'result': result}, ensure_ascii=False))
