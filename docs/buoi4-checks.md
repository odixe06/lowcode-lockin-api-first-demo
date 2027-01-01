# Kiểm tra demo 1 cho buổi 4

Kiểm tra ngày 23/12/2026 trên Linux, Python 3.14.4, Node.js 24.22.2, Node-RED 4.1.0 cài bằng npm.

## Đã chạy và đạt

- Hai unit test API.
- `scripts/check_demo.py`: 9 bước, thêm bước bật lại UI A và đọc được ticket tạo trong lúc nó tắt.
- `.archive/demo-20261223/chay_demo.py`: chạy hết kịch bản, cả ở chế độ `--auto` lẫn chế độ chờ Enter.
- Thao tác trên Chrome: tạo ticket bằng form UI A, đối chiếu cùng ID ở UI B, tắt Node-RED, tạo tiếp bằng form UI B. Bản quay: [demo.mp4](../.archive/demo-20261223/demo.mp4).

## Thay đổi so với buổi 3

- Thêm thư mục `demo/` gồm kịch bản chạy, lời thuyết minh và video.
- UI B có bố cục khác UI A để người xem dễ phân biệt. Contract API không đổi.
- API đóng kết nối SQLite sau mỗi request.
- Tắt popup cập nhật và tour của editor Node-RED ở bản chạy local.

## Chưa kiểm tra

Chưa chạy Docker Compose vì Docker daemon không bật trên máy kiểm tra. File Compose mới qua `docker compose config`. Demo chính không cần Docker.

## Quay lại demo ngày 01/01/2027

Demo mới không dùng script chạy trọn kịch bản. Người trình bày gõ từng lệnh theo [KICH_BAN.md](../demo/KICH_BAN.md), dùng cấu hình Node-RED trong `nodered/local*.js`. Đã chạy hết các lệnh và quay lại: [demo.mp4](../demo/demo.mp4). Unit test và `scripts/check_demo.py` vẫn đạt. Bản cũ nằm trong `.archive/demo-20261223/`.
