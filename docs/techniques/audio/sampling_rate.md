# Tần số lấy mẫu 16 kHz

- **Dùng ở:** `SAMPLE_RATE_HZ` trong `src/assistant/audio/recording/microphone.py`
- **Vấn đề:** âm thanh là sóng liên tục, còn máy tính chỉ lưu được các con số rời rạc. Cần quyết định mỗi giây ghi lại bao nhiêu số.
- **Cách làm:** đo độ lớn của sóng âm 16.000 lần mỗi giây. Theo định lý Nyquist, phải đo nhanh hơn gấp đôi tần số của một âm thì mới ghi lại được âm đó:

  ```
  tần số cao nhất giữ được = tần số lấy mẫu / 2 = 16.000 / 2 = 8.000 Hz
  ```
- **Vì sao chọn:** hầu hết thông tin để phân biệt tiếng nói nằm dưới 8 kHz, và model nhận giọng nói cùng bộ phát hiện tiếng nói của dự án nhận âm thanh ở mức này.

  | Mức | Giữ được âm tới | Phù hợp |
  |---|---|---|
  | 8 kHz | 4 kHz | Điện thoại kiểu cũ, dễ lẫn các âm như "s", "x" |
  | 16 kHz | 8 kHz | Nhận giọng nói |
  | 48 kHz | 24 kHz | Nhạc, phim. Dữ liệu gấp 3 lần mà không giúp nghe đúng hơn |
- **Giới hạn:** không dùng để thu nhạc. Khi phát lại phải truyền đúng tần số lúc thu: đoạn thu ở 16 kHz mà phát ở 48 kHz thì nhanh gấp 48 / 16 = 3 lần và cao giọng hẳn. Vì vậy `play_audio` có tham số `sample_rate_hz`.
