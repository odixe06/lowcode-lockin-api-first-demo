"""Phần điều khiển kịch bản demo. Chỉ dùng thư viện chuẩn của Python."""
import argparse
import json
import os
import signal
import socket
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT)]
COLOR = sys.stdout.isatty() and 'NO_COLOR' not in os.environ


def paint(code, text):
    return f'\033[{code}m{text}\033[0m' if COLOR else text


class Demo:
    """Chạy từng bước, giữ tiến trình con và ghi lại bằng chứng."""

    def __init__(self, name, ports):
        parser = argparse.ArgumentParser(description=f'Kịch bản {name}')
        parser.add_argument('--auto', action='store_true', help='chạy liền mạch, không chờ Enter')
        parser.add_argument('--node-red', help='đường dẫn node-red nếu không cài trong .runtime')
        args = parser.parse_args()
        self.auto, self.node_red = args.auto, args.node_red
        self.name = name
        self.processes = {}
        self.report = {'demo': name, 'passed': False, 'started_at': datetime.now().astimezone().isoformat(), 'steps': []}
        for sig in ('SIGTERM', 'SIGHUP'):  # đóng terminal vẫn phải tắt Node-RED
            if hasattr(signal, sig):
                signal.signal(getattr(signal, sig), signal.default_int_handler)
        busy = [p for p in ports if self._busy(p)]
        if busy:
            raise SystemExit(f'Port đang bận: {busy}. Tắt chương trình đang dùng port rồi chạy lại.')
        self.out = ROOT / 'evidence' / f'{name}-{datetime.now():%Y%m%d-%H%M%S}'
        self.out.mkdir(parents=True)
        self._tmp = tempfile.TemporaryDirectory(prefix=name + '-')
        self.state = Path(self._tmp.name)

    @staticmethod
    def _busy(port):
        with socket.socket() as sock:
            sock.settimeout(.3)
            return sock.connect_ex(('127.0.0.1', port)) == 0

    def __enter__(self):
        return self

    def __exit__(self, kind, error, trace):
        for process in reversed(self.processes.values()):
            process.stop()
        self._tmp.cleanup()
        self.report['passed'] = kind is None
        if error is not None:
            self.report['error'] = f'{kind.__name__}: {error}'
        self.save('report.json', self.report)
        print(f'\nĐã tắt mọi tiến trình của demo. Bằng chứng: {self.out}')
        if kind is KeyboardInterrupt:
            print('Dừng giữa chừng theo yêu cầu.')
            return True
        return False

    def step(self, title):
        print('\n' + paint('1;36', f'=== {title} ==='))
        self.report['steps'].append({'title': title, 'checks': []})

    def say(self, text):
        print('  ' + text)

    def check(self, claim, ok, evidence=None):
        """In kết quả thật của phép kiểm tra và dừng demo nếu sai."""
        self.report['steps'][-1]['checks'].append({'claim': claim, 'passed': bool(ok), 'evidence': evidence})
        print('  ' + (paint('1;32', '[ĐẠT] ') if ok else paint('1;31', '[SAI] ')) + claim)
        if not ok:
            raise RuntimeError('Không đạt: ' + claim)

    def conclude(self, text):
        print('  ' + paint('1;33', '=> ' + text))

    def pause(self, hint='Nhấn Enter để sang bước tiếp theo'):
        """Trả về số giây người trình bày đã dùng, hoặc None khi chạy tự động."""
        if self.auto:
            return None
        started = time.monotonic()
        input(paint('2', f'\n  -- {hint} -- '))
        if not sys.stdin.isatty():
            print()
        return round(time.monotonic() - started, 1)

    def start(self, name, process):
        self.processes[name] = process
        return process

    def stop(self, *names):
        for name in names:
            self.processes.pop(name).stop()

    def save(self, name, value):
        path = self.out / name
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    def table(self, header, rows):
        rows = [[str(c) for c in row] for row in [header, *rows]]
        widths = [max(len(row[i]) for row in rows) for i in range(len(header))]
        for index, row in enumerate(rows):
            print('    ' + '  '.join(c.ljust(w) for c, w in zip(row, widths)))
            if index == 0:
                print('    ' + '  '.join('-' * w for w in widths))
