# Demo 1: thay UI, giữ Python API và SQLite

Seminar Vendor lock in trong low code. Sinh viên: Trương Nguyễn Thùy Anh.

**Mục tiêu buổi 3:** có skeleton chạy được để kiểm chứng việc thay giao diện. Node-RED là UI A, HTML độc lập là UI B. Python API sở hữu validation, ID và lưu trữ. Hai UI không mở SQLite trực tiếp.

```mermaid
flowchart TD
 A["UI A: Node-RED template"] --> P["Proxy HTTP trong Node-RED"]
 P --> C["Python API"]
 B["UI B: HTML"] --> C
 C --> D["SQLite tickets"]
```

## Trình diễn

```bash
./demo/chuan_bi.sh
```

Sau đó gõ từng lệnh theo [kịch bản demo](demo/KICH_BAN.md), trong đó có cả lời nói và câu hỏi thường gặp. Bản quay sẵn: [demo/demo.mp4](demo/demo.mp4). Bản demo cũ chạy bằng một script nằm ở [.archive/demo-20261223](.archive/demo-20261223/KICH_BAN.md).

## Chuẩn bị môi trường

Python 3.10 trở lên có module sqlite3, Node.js và npm đủ chạy Node-RED 4.1.0. Python chỉ dùng standard library, không cần pip install. Môi trường đã kiểm tra dùng Python 3.12.16, Node.js 24.22.3 và Node-RED 4.1.0. Docker là một lựa chọn chạy khác.

Tại thư mục repo, cài runtime đã pin:

```bash
npm install --prefix .runtime node-red@4.1.0
python3 -m unittest discover -p 'test_*.py' -v
python3 scripts/run_local.py
```

Trên Windows có thể dùng WSL với các lệnh trên. Chạy mỗi repo ở terminal riêng. Ctrl+C dừng các tiến trình do launcher tạo. File dữ liệu local nằm ở `.local`, runtime npm ở `.runtime`. Launcher giữ flow đã chỉnh trong state directory ở lần chạy trước. Muốn bản sạch, dùng một tên mới qua `--state .local-session-new`, không cần xóa dữ liệu cũ.

Nếu đã cài Node-RED ở nơi khác, truyền `--node-red /duong/dan/node-red` hoặc đặt `NODE_RED_BIN`. Lệnh kiểm tra tự động dùng port tạm và thư mục dữ liệu tạm riêng, không sửa state của phiên trình bày.

Các endpoint bind localhost. Editor không có authentication và chỉ dành cho demo cá nhân. Không có credential thật trong repo. Đây là mã giáo dục, không phải ứng dụng production.

## Mở ứng dụng

- UI A: http://127.0.0.1:1880/demo
- UI B: http://127.0.0.1:8000
- API: http://127.0.0.1:8000/tickets
- Contract: http://127.0.0.1:8000/openapi.json

## Luồng xử lý và trách nhiệm module

- `nodered/flows.json` chứa `http in`, `template`, `function`, `http request`, `http response`. Template hiển thị form. Function chỉ đặt URL và header. Quy tắc title không nằm ở Function node.
- `ui/index.html` hiển thị UI B và gọi `/tickets` cùng origin với API. UI A gọi `/proxy/tickets`, proxy mới gọi Python API, vì vậy browser không cần CORS giữa hai origin.
- `api/server.py` nhận JSON, trim title, kiểm tra độ dài từ 1 đến 120 ký tự, sinh UUID, đặt status `open`, ghi thời gian UTC rồi commit SQLite.
- SQLite giữ `id`, `title`, `status`, `created_at`. Đây là schema tối thiểu. Demo chưa có phê duyệt, amount, tệp đính kèm, tài khoản hoặc audit.
- `openapi.json` mô tả request và response. `scripts/run_local.py` cấu hình môi trường. `scripts/check_demo.py` điều phối test và lưu bằng chứng.

## API cơ bản

```http
POST /tickets
Content-Type: application/json

{"title":"Yêu cầu hỗ trợ tiếng Việt"}
```

Kết quả HTTP 201 chứa đầy đủ bốn trường của ticket. Title rỗng sau trim hoặc dài hơn 120 ký tự trả HTTP 400 và không ghi thêm hàng. `GET /tickets` đọc danh sách. `GET /export` xuất cùng dữ liệu để đối chiếu. `/health` kiểm tra API sống. API không có lệnh đổi trạng thái.

## Kiểm chứng tự động bằng HTTP thật

```bash
python3 scripts/check_demo.py
```

Script tự khởi động Python API và Node-RED ở port tạm, tạo qua proxy A, đối chiếu bản ghi, kiểm tra input sai, dừng A, tạo tiếp qua đường API của B, restart API, kiểm tra SQLite, rồi bật lại UI A để xác nhận rollback. Nó lưu `report.json`, `before.json`, `after.json`, log và SQLite backup trong một thư mục mới dưới `evidence`.

Không coi test HTTP là test click browser. Thao tác trên hai form được ghi trong [báo cáo buổi 4](docs/buoi4-checks.md).

## Chạy bằng Docker Compose

```bash
cp .env.example .env
docker compose up --build -d
```

UI và API dùng các port mặc định ở trên. Trong container A, `API_URL=http://api:8000`, không dùng `localhost` của container để trỏ sang API. Dữ liệu nằm trong named volume `ticket_data`.

```bash
docker compose stop ui_a
```

Sau khi dừng UI A, mở UI B để đọc ticket cũ và tạo ticket mới. Khởi động lại A bằng `docker compose start ui_a` để xác nhận nó đọc được cả ticket tạo sau chuyển đổi. `docker compose down` giữ named volume. Tránh `down -v` khi cần giữ dữ liệu.

## Tài liệu và giới hạn

- [Kiến trúc](docs/architecture.md)
- [Test plan và bằng chứng](docs/test-plan.md)
- [Migration và rollback](docs/migration.md)
- [Báo cáo kiểm tra buổi 3](docs/buoi3-checks.md)
- [Báo cáo kiểm tra buổi 4](docs/buoi4-checks.md)

Kết luận có thể kiểm chứng: thay UI trong phạm vi tạo và đọc ticket, giữ ID, nội dung và validation. Chưa chứng minh migration cả hệ thống doanh nghiệp, identity hoặc workflow. SQLite vẫn cần quản trị và có giới hạn riêng. Python API và UI B vẫn cần bảo trì.
