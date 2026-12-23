"""Local-only process and evidence helpers. Python standard library."""
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
NO_BODY = object()

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        return sock.getsockname()[1]

def http(base, route, data=NO_BODY, headers=None, timeout=5):
    body = None if data is NO_BODY else json.dumps(data, allow_nan=False).encode()
    request = Request(base.rstrip('/') + route, body, {'Content-Type': 'application/json', **(headers or {})})
    try:
        response = urlopen(request, timeout=timeout)
    except HTTPError as error:
        response = error
    with response:
        raw = response.read().decode('utf-8')
        try:
            value = json.loads(raw)
        except ValueError:
            value = raw
        return response.status, value

def wait_http(base, route, process, seconds=30):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        require(process.proc.poll() is None, 'Process exited. See ' + str(process.log_path))
        try:
            if http(base, route)[0] == 200:
                return
        except (OSError, URLError):
            pass
        time.sleep(.15)
    raise RuntimeError('Startup timed out: ' + base + route)

def require_down(base, route):
    try:
        http(base, route)
    except (OSError, URLError):
        return
    raise RuntimeError('Endpoint remains reachable: ' + base)

def node_red_bin(value=None):
    candidates = [value, os.environ.get('NODE_RED_BIN'), str(ROOT / '.runtime/node_modules/.bin/node-red'), shutil.which('node-red')]
    for item in candidates:
        if item and Path(item).is_file():
            return Path(item).resolve()
    raise RuntimeError('Install node-red@4.1.0 in .runtime or set NODE_RED_BIN to its executable.')

def version_manifest(bin_path):
    package = bin_path.parent / 'package.json'
    node_red_version = json.loads(package.read_text())['version'] if package.exists() else 'inspect runtime log'
    return {'python': sys.version.split()[0], 'node': subprocess.check_output(['node', '--version'], text=True).strip(), 'node_red': node_red_version}

class Process:
    def __init__(self, command, log_path, env=None):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.log = self.log_path.open('ab')
        self.proc = subprocess.Popen([str(x) for x in command], cwd=ROOT, env={**os.environ, **(env or {})}, stdin=subprocess.DEVNULL, stdout=self.log, stderr=subprocess.STDOUT)

    def stop(self):
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=5)
        self.log.close()

def start_node_red(bin_path, state, port, flow=None, policy=None, env=None, log_path=None):
    state = Path(state).resolve()
    state.mkdir(parents=True, exist_ok=True)
    flow_path = state / 'flows.json'
    if not flow_path.exists():
        if flow:
            shutil.copy2(flow, flow_path)
        else:
            write_json(flow_path, [])
    settings = {
        'uiHost': '127.0.0.1', 'uiPort': port, 'flowFile': str(flow_path),
        'credentialSecret': False, 'editorTheme': {'projects': {'enabled': False}, 'tours': False},
        'telemetry': {'enabled': False, 'updateNotification': False},
    }
    config = 'module.exports = ' + json.dumps(settings)
    if policy:
        config = config[:-1] + ',"functionGlobalContext":{"policy":require(' + json.dumps(str(Path(policy).resolve())) + ')}}'
    (state / 'settings.js').write_text(config + ';\n')
    return Process(['node', bin_path, '--userDir', state, '--settings', state/'settings.js'], log_path or state/'runtime.log', env)
