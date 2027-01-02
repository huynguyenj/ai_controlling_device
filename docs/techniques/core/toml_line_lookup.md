# Tìm số dòng trong file TOML

- **Dùng ở:** `_find_line_number` trong `src/assistant/core/config/loader.py`
- **Vấn đề:** người dùng cần biết dòng nào sai, nhưng `tomllib` chỉ trả về giá trị, không cho biết vị trí.
- **Cách làm:** đọc lại file từng dòng, nhớ đang ở trong nhóm `[...]` nào, rồi tìm dòng có đúng tên nhóm và tên mục.
- **Ví dụ:** tìm `log.level`:

  ```
  1  [user]          nhóm hiện tại: user
  2  name = "Huy"    không phải nhóm log, bỏ qua
  3  [log]           nhóm hiện tại: log
  4  level = "LOUD"  đúng nhóm, đúng tên -> trả về 4
  ```
- **Vì sao chọn:** không cần thêm một thư viện TOML khác chỉ để lấy số dòng.
- **Giới hạn:** không tìm được mục viết kiểu rút gọn như `log.level = "INFO"` hay `log = { level = "INFO" }`. Khi đó thông báo chỉ nêu tên mục, không báo sai dòng.
