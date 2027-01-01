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

Chạy một lần trước buổi trình bày. Máy cần Python 3.10 trở lên, Node.js, npm, và cần mạng ở lần đầu để tải Node-RED.

```bash
./demo/chuan_bi.sh
```

Thấy dòng `SẴN SÀNG` là được. Đặt terminal bên trái, trình duyệt bên phải, rồi chạy:

```bash
python3 demo/chay_demo.py
```

Script dừng ở cuối mỗi bước để chờ Enter. Mỗi lần chạy dùng dữ liệu mới, nên có thể tập nhiều lần.

## Các bước

### Bước 1. Người dùng làm việc trên UI A

**Thao tác:** mở UI A, nhập một yêu cầu, bấm **Tạo yêu cầu**, rồi nhấn Enter ở terminal. Có thể mở thêm http://127.0.0.1:1880 để cho xem flow.

**Lời nói:** "Đây là giao diện nằm trong một Template node của Node-RED. Khi em bấm tạo, trình duyệt gọi proxy trong Node-RED, proxy chuyển sang Python API. ID vừa hiện ra là do API cấp, giao diện không tự sinh ID."

**Cần thấy:** HTTP 201, title đã được cắt khoảng trắng, status là `open`.

### Bước 2. Hai UI dùng chung API và dữ liệu

**Thao tác:** mở UI B, chỉ vào cột ID và so với UI A, rồi nhấn Enter.

**Lời nói:** "UI B là một trang HTML khác hẳn về giao diện, nhưng các ID giống hệt UI A vì cùng đọc một nguồn. Em gửi title trống và title 121 ký tự qua cả hai đường, cả hai đều trả cùng lỗi 400. Quy tắc nằm ở API nên không phải viết lại cho từng giao diện."

**Cần thấy:** hai danh sách giống nhau, bốn lần gửi sai đều bị từ chối và không có bản ghi nào lọt vào.

### Bước 3. Bỏ UI A, chuyển sang UI B

Đây là bước chính. Khi nhấn Enter ở cuối bước 2, script đã tắt tiến trình Node-RED.

**Thao tác:** tải lại UI A để thấy trình duyệt báo không kết nối được. Sang UI B, tạo thêm một ticket, rồi nhấn Enter.

**Lời nói:** "Node-RED đã tắt, giao diện low code không còn. Phần giao diện đó gắn với Node-RED nên mất theo. Dữ liệu và quy tắc thì không: ticket cũ còn đủ ID, nội dung, trạng thái, thời gian, và em vẫn tạo tiếp được."

**Cần thấy:** mọi ticket cũ nằm nguyên trong danh sách mới.

### Bước 4. Restart backend và rollback

**Thao tác:** mở lại UI A, chỉ vào ticket vừa tạo trên UI B, rồi nhấn Enter.

**Lời nói:** "Em khởi động lại API để chắc rằng dữ liệu nằm trong SQLite chứ không nằm trong bộ nhớ. Sau đó bật lại UI A. Nó đọc được cả ticket tạo lúc nó đang tắt, nên nếu UI B có lỗi thì quay về được mà không phải chép dữ liệu ngược."

### Kết luận

Terminal in bảng tổng hợp:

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

Mỗi lần chạy tạo một thư mục `evidence/demo1-<thời gian>/`:

- `before.json`, `after.json`: toàn bộ ticket trước và sau khi bỏ UI A
- `report.json`: kết quả từng phép kiểm tra
- `ui-a.log`, `api.log`: log của hai tiến trình

## Giới hạn cần nói rõ

- Demo chỉ tạo và đọc ticket, chưa có tài khoản, phân quyền, tệp đính kèm hay phê duyệt.
- SQLite là file của backend, chưa phải database server trên máy khác.
- Chưa di chuyển ứng dụng thật từ một nền tảng thương mại.

## Câu hỏi có thể gặp

**Node-RED có phải vendor không?** Node-RED là mã nguồn mở. Demo dùng nó để đại diện cho lớp UI nằm trong builder. Với nền tảng thương mại, mức phụ thuộc có thể cao hơn vì không tự host được.

**Nếu validation viết trong Function node thì sao?** Khi tắt Node-RED, quy tắc mất theo UI và phải viết lại ở UI B. Vì vậy Function trong flow này chỉ đặt URL và header.

**OpenAPI có tự chuyển giao diện không?** Không. Nó mô tả contract để UI mới biết cách gọi API.

## Khi có sự cố

- **`Port đang bận`:** còn chương trình dùng port 1880 hoặc 8000, thường là `run_local.py` hoặc Docker Compose. Tắt nó rồi chạy lại.
- **`Install node-red@4.1.0`:** chưa chạy `./demo/chuan_bi.sh`.
- **Hết thời gian trình bày:** chạy `python3 demo/chay_demo.py --auto` để đi hết kịch bản trong vài giây, hoặc mở `demo.mp4`.
