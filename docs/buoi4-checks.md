# Kiểm tra demo 1 cho buổi 4

Kiểm tra ngày 23/12/2026 trên Linux, Python 3.14.4, Node.js 24.22.2, Node-RED 4.1.0 cài bằng npm.

## Đã chạy và đạt

- Hai unit test API.
- `scripts/check_demo.py`: 9 bước, thêm bước bật lại UI A và đọc được ticket tạo trong lúc nó tắt.
- `demo/chay_demo.py`: chạy hết kịch bản, cả ở chế độ `--auto` lẫn chế độ chờ Enter.
- Thao tác trên Chrome: tạo ticket bằng form UI A, đối chiếu cùng ID ở UI B, tắt Node-RED, tạo tiếp bằng form UI B. Bản quay: [demo.mp4](../demo/demo.mp4).

## Thay đổi so với buổi 3

- Thêm thư mục `demo/` gồm kịch bản chạy, lời thuyết minh và video.
- UI B có bố cục khác UI A để người xem dễ phân biệt. Contract API không đổi.
- API đóng kết nối SQLite sau mỗi request.
- Tắt popup cập nhật và tour của editor Node-RED ở bản chạy local.

## Chưa kiểm tra

Chưa chạy Docker Compose vì Docker daemon không bật trên máy kiểm tra. File Compose mới qua `docker compose config`. Demo chính không cần Docker.
