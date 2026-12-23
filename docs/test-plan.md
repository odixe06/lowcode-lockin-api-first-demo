# Test plan demo 1

## Điều kiện và phạm vi

Dữ liệu test chỉ là ticket giả. Test tự động khởi động runtime thật, dùng database tạm, log và report riêng. Không dùng state hoặc port của phiên demo đang mở. Bản tối thiểu chưa có account, phê duyệt hay file.

## Ca tự động

1. GET UI A và B trả 200. Lưu URL và log startup.
2. POST qua proxy A tạo ticket tiếng Việt. Kỳ vọng 201, title trim, UUID và status open.
3. GET qua A bằng GET trực tiếp API. Lưu `before.json`.
4. Title chỉ khoảng trắng qua A trả 400, số ticket không tăng.
5. Dừng A và xác nhận endpoint A không kết nối được. API và UI B còn 200, ticket cũ nguyên vẹn.
6. POST trên đường API B tạo tiếp ticket. Lưu `after.json`, mọi trường của ticket cũ giữ nguyên.
7. Restart API trên cùng SQLite. GET export bằng after.json.
8. Tạo SQLite backup và kiểm tra số hàng. Đối chiếu logical record trước khi dùng backup cho phục hồi.
9. Bật lại UI A. A phải đọc được cả ticket tạo trong lúc nó tắt.

Chạy `python3 scripts/check_demo.py`. Report chỉ PASS khi mọi bước đều đạt. Hai unit test ở test_api.py kiểm tra thêm validation, Unicode, export và persistence.

## Ca thao tác browser ở buổi 4

Mở A, nhập ticket, chụp màn hình có ID. Mở B, đối chiếu đúng ID. Dừng A bằng Compose, chụp trạng thái lỗi của A, rồi tạo ticket trên form B. Khởi động A lại và xác nhận nó đọc được cả ticket mới. Chụp Network request khi cần chứng minh B không gọi Node-RED.

## Bằng chứng trước và sau

Trước dừng A: commit và version, flow, OpenAPI, before.json, ID và ảnh form A/B. Sau dừng A: log stop, endpoint A không kết nối, UI B còn hoạt động, after.json, ảnh ticket mới. Sau restart API: export khớp after.json, log và backup.

Không coi kiểm tra GET HTML hoặc POST bằng script là bằng chứng đã click form trong browser. Giữ các ảnh đó ở bước manual riêng.
