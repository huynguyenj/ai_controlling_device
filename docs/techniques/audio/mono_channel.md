# Thu một kênh

- **Dùng ở:** `channels=1` và `recording[:, 0]` trong `record_audio`
- **Vấn đề:** nhiều micro báo có hai kênh trái và phải, trong khi model chỉ nhận một.
- **Cách làm:** yêu cầu một kênh ngay khi thu. `sounddevice` luôn trả về bảng hai chiều `(số mẫu, số kênh)`, nên lấy cột đầu tiên để được mảng một chiều:

  ```
  (80.000, 1)  --[:, 0]-->  (80.000,)
  ```
- **Vì sao chọn:** hai kênh chỉ giúp biết âm đến từ phía nào, không giúp hiểu nội dung, mà dữ liệu gấp đôi.
- **Giới hạn:** không biết được người nói đứng ở phía nào, và không tách được hai người nói cùng lúc dựa vào vị trí.
