"""Start both UI and backend without Docker. Stop with Ctrl+C."""
import argparse
import sys
import time
from pathlib import Path
from runtime_support import ROOT, Process, node_red_bin, start_node_red, wait_http

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--node-red')
    parser.add_argument('--api-port', type=int, default=8000)
    parser.add_argument('--ui-port', type=int, default=1880)
    parser.add_argument('--state', default=str(ROOT/'.local'))
    args = parser.parse_args()
    state = Path(args.state).resolve()
    state.mkdir(parents=True, exist_ok=True)
    binary = node_red_bin(args.node_red)
    processes = []
    try:
        api = Process([sys.executable, ROOT/'api/server.py', '--port', args.api_port, '--db', state/'tickets.db'], state/'api.log')
        processes.append(api)
        base = f'http://127.0.0.1:{args.api_port}'
        wait_http(base, '/health', api)
        ui = start_node_red(binary, state/'ui-a', args.ui_port, ROOT/'nodered/flows.json', env={'API_URL': base})
        processes.append(ui)
        wait_http(f'http://127.0.0.1:{args.ui_port}', '/demo', ui)
        print(f'UI A: http://127.0.0.1:{args.ui_port}/demo\nUI B: {base}\nState: {state}\nCtrl+C stops both processes.', flush=True)
        while all(p.proc.poll() is None for p in processes):
            time.sleep(.5)
    except KeyboardInterrupt:
        pass
    finally:
        for process in reversed(processes):
            process.stop()

if __name__ == '__main__':
    main()
