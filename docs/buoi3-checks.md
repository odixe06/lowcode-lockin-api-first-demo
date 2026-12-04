# Kiểm tra skeleton buổi 3

Kiểm tra ngày 05/12/2026 theo giờ Việt Nam. Dữ liệu và policy đều giả định cho seminar.

- Môi trường: Python 3.12.16, Node.js v24.22.3, Node-RED 4.1.0.
- Kết quả: 8 bước kiểm tra đạt.
- [Report JSON và hash các artifact](evidence/buoi3/report.json).
- [Test plan](test-plan.md) và [kịch bản migration](migration.md).

Hai unit test API đạt. Drill dùng Node-RED thật qua HTTP, tạo dữ liệu qua proxy A, dừng A, tạo tiếp qua API của B và restart API. Script kiểm tra HTML được phục vụ nhưng chưa tự click form trong browser.

Elapsed trong report bao gồm startup, test và cleanup của drill tự động. Không dùng làm benchmark chi phí migration hay thời gian thao tác editor.

Môi trường kiểm tra không có Docker, nên chưa chạy trực tiếp Docker Compose. File Compose đã đọc và kiểm tra cấu trúc YAML, luồng thực thi được kiểm chứng bằng Python và Node-RED npm. CI được cấu hình chạy unit và drill HTTP; xem trạng thái workflow thực tế trên GitHub. Ảnh click browser và diễn tập editor là bước manual cho buổi 4.
