"""Real HTTP migration drill on isolated ports and temporary state."""
import argparse
import json
import sqlite3
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from runtime_support import ROOT, Process, digest, free_port, http, node_red_bin, require, require_down, start_node_red, version_manifest, wait_http, write_json

def run(out, binary):
    started = time.monotonic()
    report = {'passed': False, 'started_at_utc': datetime.now(timezone.utc).isoformat(), 'steps': [], 'versions': version_manifest(binary), 'files': {p: digest(ROOT/p) for p in ['api/server.py','nodered/flows.json','ui/index.html','openapi.json']}}
    processes = []
    def record(name, ok, evidence):
        report['steps'].append({'name': name, 'passed': bool(ok), 'evidence': evidence})
        write_json(out/'report.json', report)
        require(ok, name)
    try:
        with tempfile.TemporaryDirectory(prefix='demo1-') as tmp:
            tmp = Path(tmp)
            api_port, ui_port = free_port(), free_port()
            base, ui_base = f'http://127.0.0.1:{api_port}', f'http://127.0.0.1:{ui_port}'
            def start_api():
                p = Process([sys.executable, ROOT/'api/server.py', '--port', api_port, '--db', tmp/'tickets.db'], out/'api.log')
                processes.append(p)
                wait_http(base, '/health', p)
                return p
            api = start_api()
            ui = start_node_red(binary, tmp/'ui-a', ui_port, ROOT/'nodered/flows.json', env={'API_URL': base}, log_path=out/'ui-a.log')
            processes.append(ui)
            wait_http(ui_base, '/demo', ui)
            record('UI A and UI B HTML accessible', http(ui_base,'/demo')[0] == 200 and http(base,'/')[0] == 200, {'api':base,'ui_a':ui_base})
            status, row = http(ui_base, '/proxy/tickets', {'title':'  Yêu cầu từ UI A  '})
            record('Create through real Node-RED proxy', status == 201 and row['title'] == 'Yêu cầu từ UI A', {'status':status,'row':row})
            before = http(base,'/export')[1]
            write_json(out/'before.json', before)
            record('UI A and API share data', http(ui_base,'/proxy/tickets')[1] == before == [row], before)
            status, invalid = http(ui_base,'/proxy/tickets',{'title':' '})
            record('Validation survives proxy', status == 400 and http(base,'/tickets')[1] == before, invalid)
            ui.stop()
            require_down(ui_base, '/demo')
            record('UI A stopped and old records retained', http(base,'/tickets')[1] == before and http(base,'/')[0] == 200, before)
            status, second = http(base,'/tickets',{'title':'Tạo tiếp qua đường API của UI B'})
            after = http(base,'/export')[1]
            write_json(out/'after.json', after)
            record('Continue after UI A stop', status == 201 and after == before+[second], after)
            api.stop()
            api = start_api()
            record('SQLite survives API restart', http(base,'/export')[1] == after, after)
            with sqlite3.connect(tmp/'tickets.db') as source, sqlite3.connect(out/'tickets-backup.db') as backup:
                source.backup(backup)
            record('SQLite backup contains both rows', sqlite3.connect(out/'tickets-backup.db').execute('SELECT count(*) FROM tickets').fetchone()[0] == 2, 'tickets-backup.db')
            ui = start_node_red(binary, tmp/'ui-a', ui_port, log_path=out/'ui-a.log', env={'API_URL': base})
            processes.append(ui)
            wait_http(ui_base, '/demo', ui)
            record('Rollback: UI A reads tickets created after cutover', http(ui_base,'/proxy/tickets')[1] == after, after)
            report['passed'] = True
    finally:
        for process in reversed(processes):
            process.stop()
        report['elapsed_seconds'] = round(time.monotonic()-started,3)
        report['scope'] = 'Real HTTP and persistence. Browser interaction, authentication and authorization are separate manual checks.'
        write_json(out/'report.json',report)
    print('PASS demo 1: '+str(len(report['steps']))+' checks. Evidence: '+str(out))

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--node-red')
    parser.add_argument('--out',default=str(ROOT/'evidence'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')))
    args=parser.parse_args()
    output=Path(args.out).resolve(); output.mkdir(parents=True,exist_ok=False)
    run(output,node_red_bin(args.node_red))
