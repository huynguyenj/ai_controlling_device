# Tính số mẫu và dung lượng

- **Dùng ở:** `record_audio` trong `src/assistant/audio/recording/microphone.py`
- **Vấn đề:** `sounddevice` cần biết phải thu bao nhiêu mẫu, còn người gọi chỉ nghĩ theo giây.
- **Cách làm:**

  ```
  số mẫu     = số giây × tần số lấy mẫu
  dung lượng = số mẫu × số byte mỗi mẫu × số kênh
  ```
- **Ví dụ:** thu 5 giây, mỗi mẫu là `float32` (4 byte), một kênh:

  ```
  5 × 16.000     = 80.000 mẫu
  80.000 × 4 × 1 = 320.000 byte, khoảng 0,3 MB
  ```
- **Vì sao dùng `round`:** số giây có thể lẻ mà số mẫu phải là số nguyên, và máy tính nhân số lẻ đôi khi lệch rất nhỏ. Ví dụ `1.001 * 16000` ra `16015.999999999998`. `round` cho đúng 16016, còn `int` cắt xuống 16015.
- **Giới hạn:** chỉ dùng khi biết trước thời lượng. Giữ phím để nói và nghe liên tục không biết trước người dùng nói bao lâu, nên sẽ cần cách thu khác.
