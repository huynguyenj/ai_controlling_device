# Chuẩn hóa Unicode tiếng Việt

- **Dùng ở:** `normalize_text` trong `prototype/router.py`
- **Vấn đề:** cùng một chữ nhìn giống hệt nhau nhưng máy lưu theo cách khác nhau, nên so sánh ra khác nhau.
- **Cách làm:**
  1. Đưa về dạng NFC, tức mỗi chữ có dấu là một ký tự duy nhất.
  2. Đổi thành chữ thường, thay dấu câu bằng khoảng trắng.
  3. Đổi kiểu đặt dấu mới sang kiểu cũ ở cuối từ.
- **Ví dụ:**

  | Trường hợp | Trước | Sau |
  |---|---|---|
  | Dạng lưu | "ở" gồm 3 ký tự: o, dấu móc, dấu hỏi | "ở" gồm 1 ký tự |
  | Kiểu đặt dấu | "khoá" | "khóa" |
  | Cả câu | "Khoá  máy!" | "khóa máy" |
- **Vì sao chọn:** chuẩn hóa một lần ở đầu thì mọi mẫu câu phía sau chỉ cần viết một kiểu.
- **Giới hạn:** chỉ đổi kiểu đặt dấu cho các cặp `oa`, `oe` ở cuối từ. Cặp `uy`, ví dụ "thuý" và "thúy", chưa được xử lý.
