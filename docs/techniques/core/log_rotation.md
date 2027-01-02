# Xoay vòng file log

- **Dùng ở:** `MAX_FILE_BYTES`, `BACKUP_FILE_COUNT` trong `src/assistant/core/diagnostics/log_setup.py`
- **Vấn đề:** ứng dụng chạy cả ngày, log ghi mãi sẽ đầy ổ đĩa.
- **Cách làm:** file đạt 1 MB thì đổi tên thành `.1`, file `.1` cũ thành `.2`, cứ thế tiếp. File cũ nhất bị xóa.

  ```
  dung lượng tối đa = (1 file đang ghi + 3 file cũ) × 1 MB = 4 MB
  ```
- **Vì sao chọn:** có sẵn trong Python và luôn giới hạn được dung lượng. Chia file theo ngày thì một ngày lỗi nhiều vẫn có thể ghi rất lớn.
- **Giới hạn:** lỗi xảy ra đã lâu có thể không còn trong log.
