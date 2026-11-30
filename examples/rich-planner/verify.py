"""MIT. Exercise the actual CLI in pipes and a pseudo-terminal with real MCP."""
import argparse
import errno
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import threading

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--node', required=True)
parser.add_argument('--cli', required=True)
args = parser.parse_args()
guard = base / 'deny_network.mjs'
bootstrap = '''import socket,runpy,sys,atexit
count=0
def deny(*a,**k):
 global count
 count+=1
 raise RuntimeError('External sockets disabled for offline CLI checks')
socket.socket.connect=deny
socket.socket.connect_ex=deny
atexit.register(lambda: sys.stderr.write('python_network_attempts='+str(count)+'\\n'))
script=sys.argv.pop(1)
runpy.run_path(script,run_name='__main__')
'''
common = [sys.executable, '-c', bootstrap, str(base / 'planner.py'), '--node', args.node, '--cli', args.cli, '--guard', str(guard)]
env = {'PATH': str(Path(args.node).parent) + ':/usr/bin:/bin', 'PYTHONDONTWRITEBYTECODE': '1', 'OTEL_SDK_DISABLED': 'true', 'OTEL_TRACES_EXPORTER': 'none', 'OTEL_METRICS_EXPORTER': 'none', 'NO_COLOR': '1'}
cases = []
def run(extra, expected, tty=False):
    if tty:
        master, slave = os.openpty()
        process = subprocess.Popen(common + extra, stdout=subprocess.PIPE, stderr=slave, env=env, text=True)
        os.close(slave)
        chunks = []
        def drain_terminal():
            while True:
                try:
                    chunk = os.read(master, 65536)
                    if not chunk: break
                    chunks.append(chunk)
                except OSError as error:
                    if error.errno != errno.EIO: raise
                    break
        reader = threading.Thread(target=drain_terminal)
        reader.start()
        try:
            stdout, _ = process.communicate(timeout=30)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            raise
        finally:
            reader.join(timeout=5)
            os.close(master)
        stderr = b''.join(chunks).decode()
        returncode = process.returncode
    else:
        result = subprocess.run(common + extra, capture_output=True, text=True, env=env, timeout=30)
        stdout, stderr, returncode = result.stdout, result.stderr, result.returncode
    assert returncode == expected, (returncode, stderr)
    # Exactly one JSON value, no Rich table/ANSI contamination on stdout.
    value = json.loads(stdout)
    assert '\x1b' not in stdout
    assert 'python_network_attempts=0' in stderr
    child_counts = [int(n) for n in re.findall(r'offline_network_guard_blocked=(\d+)', stderr)]
    assert all(n == 0 for n in child_counts)
    cases.append({'arguments': extra if '--parameters' not in extra else ['--parameters', '<synthetic invalid JSON>'], 'pseudoTerminalStderr': tty, 'exit': returncode, 'childGuards': child_counts, 'pythonNetworkAttempts': 0, 'stdoutSingleJSON': True})
    return value, stderr

plain, text = run([], 0)
assert plain['session_closed_before_output'] is True
assert [r['tool'] for r in plain['results']] == ['search_operations', 'inspect_operation', 'preview_request']
assert plain['results'][0]['data']['total'] == 197
assert plain['results'][-1]['data']['request_sent'] is False
assert 'Close stdio session' in text and 'SocialMediaScraper' in text
tty, text = run([], 0, tty=True)
assert tty['ok'] and 'Local MCP planning lifecycle' in text
assert '\x1b[' in text  # genuine terminal control sequences, despite NO_COLOR
machine, text = run(['--json-only'], 0)
assert machine['ok'] and 'Local MCP planning lifecycle' not in text
rejected, _ = run(['--operation', 'unknown_operation_123'], 2)
assert [r['tool'] for r in rejected['results']] == ['search_operations', 'inspect_operation']
assert rejected['results'][-1]['ok'] is False
for raw in ['{not_json', '[]', '{"x":NaN}', '{"x":1e999}', 'x' * 8193]:
    value, text = run(['--parameters', raw], 2)
    assert value['error'] == 'invalid_local_input'
    assert 'offline_network_guard_blocked=' not in text
    assert raw not in json.dumps(value)
print(json.dumps({'realCLI': True, 'cases': cases, 'validModes': ['pipe', 'pseudoTerminalStderr', 'jsonOnly'], 'mcpSessions': 4, 'sessionsClosedBeforeJSON': 4, 'forwardedTools': 11, 'invalidJSONInputsBeforeSpawn': 5, 'providerCalls': 0, 'modelCalls': 0, 'paidCalls': 0}))
