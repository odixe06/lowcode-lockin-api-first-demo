# Migration và rollback demo 1

1. Baseline: chạy A và API. Tạo ticket, lưu export và bốn trường của nó. Xác nhận B đọc đúng dữ liệu trước khi chuyển.
2. Cutover: dừng duy nhất UI A, giữ API và SQLite. Đọc và tạo tiếp qua B. Chụp bằng chứng endpoint A không truy cập được.
3. Acceptance: tập cũ còn nguyên, ticket mới ghi được, validation còn trả 400 cho input sai.
4. Rollback: bật A lại, không phục hồi bản SQLite cũ đè lên dữ liệu mới. A đọc chính database hiện tại qua API nên phải thấy ticket B vừa tạo.
5. Nếu restore backup trên môi trường khác, khôi phục vào đường dẫn mới và đối chiếu trước khi đưa vào dùng. SQLite backup không thay thế quy trình đối soát nếu cả hai môi trường đã phát sinh ghi.

Tự động hóa các bước cốt lõi bằng scripts/check_demo.py. Test HTTP chưa thay cho kiểm tra form browser.
