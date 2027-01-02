# Đọc code bằng cây cú pháp

- **Dùng ở:** `find_import_violations` trong `tests/test_import_rules.py`
- **Vấn đề:** cần tự động phát hiện chức năng này import chức năng kia trái quy tắc.
- **Cách làm:** thư viện `ast` có sẵn của Python đổi code thành cây, mỗi lệnh là một nút. Duyệt cây, lấy ra các nút import rồi đối chiếu với quy tắc.
- **Ví dụ:** `from assistant.guard import ActionGuard` thành nút `ImportFrom` có `module = "assistant.guard"`. File thuộc `router` nên bị báo lỗi.
- **Vì sao chọn:** tìm bằng chuỗi hay regex dễ nhầm với comment và chuỗi ký tự có chữ "import". `ast` hiểu đúng cấu trúc, và không chạy code đang kiểm tra.
- **Giới hạn:** không thấy được import tạo lúc chạy như `importlib.import_module(...)`.
