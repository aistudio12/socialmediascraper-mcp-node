"""MIT. Optional local test guard; run with offline_client.py's arguments.

This denies outgoing sockets before importing the client library. It does not
intercept stdio and does not substitute a fake MCP client or server response.
"""
from pathlib import Path
import runpy
import os
import tempfile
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
# Use only empty task-local AWS files; do not consume a developer's AWS profile.
for key in list(os.environ):
    if key.startswith('AWS_'):
        del os.environ[key]
os.environ.pop('BOTO_CONFIG', None)
with tempfile.TemporaryDirectory(prefix='socialmediascraper-offline-aws-') as folder:
    for key, filename in [('AWS_CONFIG_FILE', 'config'), ('AWS_SHARED_CREDENTIALS_FILE', 'credentials')]:
        path = Path(folder) / filename
        path.write_text('')
        path.chmod(0o600)
        os.environ[key] = str(path)
    os.environ['AWS_EC2_METADATA_DISABLED'] = 'true'
    sys.argv = [str(script), *sys.argv[1:]]
    runpy.run_path(str(script), run_name='__main__')
if attempts:
    raise RuntimeError(f'Unexpected outgoing socket attempts: {attempts}')
print(f'python_client_network_attempts={attempts}', file=sys.stderr)
