# Kịch bản demo 1: thay UI, giữ API và dữ liệu

Đề tài: Vendor lock in trong low code. Nhóm 14, SE400. Sinh viên: Trương Nguyễn Thùy Anh.

Demo này nối tiếp slide 3 đến 7 của buổi 3 và mất khoảng 5 phút nếu vừa làm vừa nói. Bản quay sẵn: [demo.mp4](demo.mp4).

## Vấn đề cần chứng minh

Doanh nghiệp muốn đổi công cụ xây giao diện nhưng vẫn cần dữ liệu và quy tắc đang dùng. Nếu validation, binding và lưu trữ đều gắn với builder, đổi giao diện sẽ kéo theo phải làm lại cả ba.

Giả thuyết: khi nghiệp vụ và dữ liệu nằm sau API, có thể bỏ hẳn UI low code mà ticket cũ vẫn giữ nguyên ID và quy tắc không đổi.

| Thành phần | Vai trò | Địa chỉ |
|---|---|---|
| UI A | Giao diện viết trong Template node của Node-RED | http://127.0.0.1:1880/demo |
| UI B | Trang HTML độc lập, không đi qua Node-RED | http://127.0.0.1:8000 |
| Python API | Validation, cấp UUID, lưu SQLite | http://127.0.0.1:8000/tickets |

## Chuẩn bị

Chạy một lần trước buổi trình bày. Máy cần Python 3.10 trở lên, Node.js, npm, `curl` 7.82 trở lên, `jq`, và cần mạng ở lần đầu để tải Node-RED.

```bash
./demo/chuan_bi.sh
```

Thấy dòng `SẴN SÀNG` là được. Đặt terminal bên trái, trình duyệt bên phải, rồi gõ lần lượt các lệnh bên dưới. Lệnh và thứ tự giống hệt bản quay.

### Mở terminal

Đứng ở thư mục repo. Lệnh đầu đưa Node-RED của repo vào `PATH`, lệnh sau xóa dữ liệu của lần tập trước.

```bash
export PATH="$PWD/.runtime/node_modules/.bin:$PATH"
rm -rf .local/demo
```

Các server chạy nền bằng `&`, log nằm trong `.local/demo/`. Gõ `jobs` để xem server nào đang chạy. Sau khi bật một server, đợi khoảng 3 đến 5 giây rồi mới gõ lệnh kế tiếp.

## Các bước

### Bước 1. Chạy API và UI A

```bash
mkdir -p .local/demo/ui-a && cp nodered/flows.json .local/demo/ui-a/
python3 api/server.py --db .local/demo/tickets.db &> .local/demo/api.log &
curl -s localhost:8000/health; echo
node-red -s nodered/local.js -u .local/demo/ui-a &> .local/demo/ui-a.log &
grep "Started flows" .local/demo/ui-a.log
```

**Trình duyệt:** mở http://127.0.0.1:1880/demo, nhập một yêu cầu, bấm **Tạo yêu cầu**.

Tạo thêm một ticket bằng lệnh, cố ý để thừa khoảng trắng, rồi bấm **Tải lại** trên UI A:

```bash
curl -s localhost:1880/proxy/tickets --json '{"title":"  Hỗ trợ máy in  "}' | jq
```

**Lời nói:** "Đây là giao diện nằm trong một Template node của Node-RED. Khi em bấm tạo, trình duyệt gọi proxy trong Node-RED, proxy chuyển sang Python API. ID do API cấp, giao diện không tự sinh ID."

**Cần thấy:** title đã được cắt khoảng trắng, có `id`, status là `open`.

### Bước 2. Hai UI dùng chung API và dữ liệu

**Trình duyệt:** mở http://127.0.0.1:8000, chỉ vào cột ID.

```bash
curl -s localhost:8000/export > .local/demo/truoc.json
diff <(curl -s localhost:1880/proxy/tickets) .local/demo/truoc.json && echo "Giống nhau"
```

Gửi title trống, rồi title 121 ký tự, qua cả hai đường:

```bash
curl -s -w ' %{http_code}\n' localhost:1880/proxy/tickets --json '{"title":"   "}'
curl -s -w ' %{http_code}\n' localhost:8000/tickets --json '{"title":"   "}'
T=$(printf 'x%.0s' {1..121}); echo ${#T}
curl -s -w ' %{http_code}\n' localhost:1880/proxy/tickets --json "{\"title\":\"$T\"}"
curl -s -w ' %{http_code}\n' localhost:8000/tickets --json "{\"title\":\"$T\"}"
diff <(curl -s localhost:8000/export) .local/demo/truoc.json && echo "Không ghi thêm gì"
```

**Lời nói:** "UI B là một trang HTML khác hẳn, nhưng các ID giống hệt UI A vì cùng đọc một nguồn. Title trống và title quá dài đều bị từ chối như nhau ở cả hai đường. Quy tắc nằm ở API nên không phải viết lại cho từng giao diện."

**Cần thấy:** bốn lần gửi sai đều trả 400 với cùng nội dung lỗi, dữ liệu không đổi.

### Bước 3. Bỏ UI A, chuyển sang UI B

Đây là bước chính.

```bash
jobs
kill %node-red
curl localhost:1880/demo
```

**Trình duyệt:** tải lại UI A để thấy trình duyệt báo không kết nối được. Sang UI B, tạo thêm một ticket.

```bash
curl -s localhost:8000/export > .local/demo/sau.json
jq length .local/demo/truoc.json .local/demo/sau.json
jq -n --slurpfile a .local/demo/truoc.json --slurpfile b .local/demo/sau.json '$a[0] - $b[0]'
```

Lệnh cuối lấy danh sách cũ trừ danh sách mới. Kết quả `[]` nghĩa là không ticket cũ nào bị mất hoặc bị đổi.

**Lời nói:** "Node-RED đã tắt, giao diện low code không còn. Dữ liệu và quy tắc thì vẫn còn: ticket cũ giữ đủ ID, nội dung, trạng thái, thời gian, và em vẫn tạo tiếp được."

**Cần thấy:** `curl` báo không kết nối được, số ticket tăng từ 2 lên 3, phép trừ ra `[]`.

### Bước 4. Restart API, rồi bật lại UI A

```bash
kill %python3
python3 api/server.py --db .local/demo/tickets.db &> .local/demo/api.log &
diff <(curl -s localhost:8000/export) .local/demo/sau.json && echo "Còn đủ dữ liệu"
node-red -s nodered/local.js -u .local/demo/ui-a &> .local/demo/ui-a.log &
diff <(curl -s localhost:1880/proxy/tickets) .local/demo/sau.json && echo "UI A đọc đủ"
```

**Trình duyệt:** mở lại UI A, chỉ vào ticket vừa tạo trên UI B.

**Lời nói:** "Em khởi động lại API để chắc rằng dữ liệu nằm trong SQLite chứ không nằm trong bộ nhớ. Sau đó bật lại UI A. Nó đọc được cả ticket tạo lúc nó đang tắt, nên nếu UI B có lỗi thì quay về được mà không phải chép dữ liệu ngược."

Xong thì tắt cả hai server:

```bash
kill %node-red %python3
```

### Kết luận

| Thành phần | Khi thay UI A bằng UI B |
|---|---|
| SQLite, dữ liệu | Giữ nguyên |
| `api/server.py`, `openapi.json` | Giữ nguyên |
| `nodered/flows.json` (UI A) | Bỏ, không dùng lại được ngoài Node-RED |
| `ui/index.html` (UI B) | Phải viết riêng |

**Lời nói:** "API first thu hẹp phần phải làm lại xuống còn giao diện. Đổi lại, nhóm phải tự viết và bảo trì API."

## Demo trả lời câu hỏi nghiên cứu nào

- **RQ1, lock in nằm ở lớp nào:** thấy trực tiếp ở lớp UI. Tắt Node-RED thì UI A mất.
- **RQ3, API first giảm được gì:** giữ được lớp dữ liệu và nghiệp vụ, vẫn phải viết lại UI.
- **RQ4, kiểm chứng ra sao:** bỏ một thành phần thật rồi đối chiếu dữ liệu trước và sau.

## Bằng chứng

Các file sau nằm trong `.local/demo/` và bị xóa khi chạy lại `rm -rf .local/demo`:

- `truoc.json`, `sau.json`: toàn bộ ticket trước và sau khi bỏ UI A
- `tickets.db`: file SQLite
- `ui-a.log`, `api.log`: log của hai tiến trình

Muốn có báo cáo lưu lâu dài trong `evidence/` thì chạy `python3 scripts/check_demo.py`.

## Giới hạn cần nói rõ

- Demo chỉ tạo và đọc ticket, chưa có tài khoản, phân quyền, tệp đính kèm hay phê duyệt.
- SQLite là file của backend, chưa phải database server trên máy khác.
- Chưa di chuyển ứng dụng thật từ một nền tảng thương mại.

## Câu hỏi có thể gặp

**Node-RED có phải vendor không?** Node-RED là mã nguồn mở. Demo dùng nó để đại diện cho lớp UI nằm trong builder. Với nền tảng thương mại, mức phụ thuộc có thể cao hơn vì không tự host được.

**Nếu validation viết trong Function node thì sao?** Khi tắt Node-RED, quy tắc mất theo UI và phải viết lại ở UI B. Vì vậy Function trong flow này chỉ đặt URL và header.

**OpenAPI có tự chuyển giao diện không?** Không. Nó mô tả contract để UI mới biết cách gọi API.

## Khi có sự cố

- **`address already in use` trong log:** còn chương trình dùng port 1880 hoặc 8000, thường là lần tập trước, `run_local.py` hoặc Docker Compose. Gõ `jobs` rồi `kill`, hoặc tìm bằng `ss -ltnp`.
- **`node-red: command not found`:** chưa chạy `./demo/chuan_bi.sh`, hoặc mở terminal mới mà chưa gõ lại lệnh `export PATH`.
- **`curl` báo không kết nối được ngay sau khi bật server:** server chưa lên xong, đợi vài giây rồi gõ lại.
- **`kill: no such job`:** server được bật ở terminal khác. Mọi lệnh phải gõ trong cùng một terminal.
- **Hết thời gian trình bày:** mở `demo.mp4`.
