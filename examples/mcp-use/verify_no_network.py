"""MIT. Optional local test guard; run with offline_client.py's arguments.

This denies outgoing sockets before importing the client library. It does not
intercept stdio and does not substitute a fake MCP client or server response.
"""
from pathlib import Path
import runpy
import socket
import sys

attempts = 0

def deny(*args, **kwargs):
    global attempts
    attempts += 1
    raise RuntimeError('Outgoing network disabled for local MCP client verification')

socket.socket.connect = deny
socket.socket.connect_ex = deny
script = Path(__file__).with_name('offline_client.py')
sys.argv = [str(script), *sys.argv[1:]]
runpy.run_path(str(script), run_name='__main__')
if attempts:
    raise RuntimeError(f'Unexpected outgoing socket attempts: {attempts}')
print(f'python_client_network_attempts={attempts}', file=sys.stderr)
