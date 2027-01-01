"""Demo 1: thay UI low code, giữ API và dữ liệu. Chạy: python3 demo/chay_demo.py"""
import sys
from trinh_dien import ROOT, Demo
from runtime_support import Process, http, node_red_bin, require_down, start_node_red, wait_http

UI_A, API = 'http://127.0.0.1:1880', 'http://127.0.0.1:8000'


def main():
    with Demo('demo1', [1880, 8000]) as demo:
        binary = node_red_bin(demo.node_red)

        def start_api():
            process = demo.start('api', Process([sys.executable, ROOT / 'api/server.py', '--port', 8000, '--db', demo.state / 'tickets.db'], demo.out / 'api.log'))
            wait_http(API, '/health', process)

        def start_ui_a():
            process = demo.start('ui-a', start_node_red(binary, demo.state / 'ui-a', 1880, ROOT / 'nodered/flows.json', env={'API_URL': API}, log_path=demo.out / 'ui-a.log'))
            wait_http(UI_A, '/demo', process)

        def show(rows):
            demo.table(['id', 'title', 'status'], [[r['id'], r['title'], r['status']] for r in rows])

        demo.step('Bước 1. Hiện trạng: người dùng làm việc trên UI A (Node-RED)')
        start_api()
        start_ui_a()
        demo.say(f'UI A: {UI_A}/demo    Flow của UI A: {UI_A}')
        demo.say(f'UI B: {API}')
        status, first = http(UI_A, '/proxy/tickets', {'title': '  Yêu cầu hỗ trợ máy in  '})
        demo.check('Tạo ticket qua UI A: HTTP 201, API trim title, cấp UUID, đặt status open',
                   status == 201 and first['title'] == 'Yêu cầu hỗ trợ máy in' and first['status'] == 'open', first)
        demo.pause('Tạo thêm một ticket trên UI A, rồi nhấn Enter')

        demo.step('Bước 2. Hai UI, cùng API và dữ liệu')
        before = http(API, '/export')[1]
        demo.save('before.json', before)
        show(before)
        demo.check('Danh sách qua UI A và UI B giống hệt nhau', http(UI_A, '/proxy/tickets')[1] == http(API, '/tickets')[1] == before)
        for label, title in (('trống', '   '), ('dài 121 ký tự', 'x' * 121)):
            a, b = http(UI_A, '/proxy/tickets', {'title': title}), http(API, '/tickets', {'title': title})
            demo.check(f'Title {label}: cả hai đường trả cùng lỗi HTTP 400', a == b and a[0] == 400, {'ui_a': a, 'ui_b': b})
        demo.check('Ticket bị từ chối không được ghi vào dữ liệu', http(API, '/export')[1] == before)
        demo.pause('Mở UI B, đối chiếu ID với UI A, rồi nhấn Enter')

        demo.step('Bước 3. Bỏ UI A, chuyển sang UI B')
        demo.stop('ui-a')
        require_down(UI_A, '/demo')
        demo.check('Node-RED đã tắt, UI A không còn truy cập được', True)
        demo.check('Ticket cũ giữ nguyên id, title, status, created_at', http(API, '/export')[1] == before)
        status, second = http(API, '/tickets', {'title': 'Yêu cầu tạo sau khi bỏ UI A'})
        demo.check('Tạo tiếp ticket theo đường của UI B: HTTP 201', status == 201, second)
        demo.pause('Tải lại UI A (báo lỗi), tạo ticket trên UI B, rồi nhấn Enter')
        after = http(API, '/export')[1]
        demo.save('after.json', after)
        show(after)
        demo.check(f'{len(before)} ticket cũ còn nguyên trong {len(after)} ticket hiện có', all(row in after for row in before) and len(after) > len(before))

        demo.pause()

        demo.step('Bước 4. Restart backend và rollback về UI A')
        demo.stop('api')
        start_api()
        demo.check('Restart API: SQLite còn đủ dữ liệu', http(API, '/export')[1] == after)
        start_ui_a()
        demo.check('Bật lại UI A: đọc được cả ticket tạo lúc nó đang tắt', http(UI_A, '/proxy/tickets')[1] == after)

        demo.pause('Mở lại UI A, rồi nhấn Enter')

        demo.step('Kết luận')
        demo.table(['Thành phần', 'Khi thay UI A bằng UI B'], [
            ['SQLite, dữ liệu', 'Giữ nguyên'],
            ['api/server.py, openapi.json', 'Giữ nguyên'],
            ['nodered/flows.json (UI A)', 'Bỏ, không dùng lại được ngoài Node-RED'],
            ['ui/index.html (UI B)', 'Phải viết riêng'],
        ])
        demo.conclude('Đổi được UI mà giữ API và dữ liệu. Nhóm vẫn phải viết UI mới và bảo trì API.')
        demo.pause('Nhấn Enter để kết thúc')


if __name__ == '__main__':
    main()
