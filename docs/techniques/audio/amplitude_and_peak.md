# Biên độ và mức to nhất

- **Dùng ở:** `dtype="float32"` trong `record_audio`, và lệnh kiểm tra micro trong `docs/SETUP.md`
- **Vấn đề:** cần biết micro thu quá nhỏ, vừa, hay bị rè mà không phải chỉ dựa vào tai nghe.
- **Cách làm:** mỗi mẫu là một số từ -1,0 tới 1,0. Số 0 là im lặng, càng xa 0 càng to. Sóng âm dao động cả hai phía nên phải lấy trị tuyệt đối trước khi tìm số lớn nhất:

  ```
  mức to nhất = max(|mẫu|)
  ```

  Tai người cảm nhận độ to theo cấp số nhân, nên kỹ thuật âm thanh thường đổi sang decibel. 0 dB là mức tối đa, số càng âm càng nhỏ:

  ```
  decibel = 20 × log10(mức to nhất)
  ```
- **Ví dụ:** đo micro ngày 02/01/2027:

  | Lần đo | Mức to nhất | Decibel | Nhận xét |
  |---|---|---|---|
  | Đầu tiên | 0,054 | -25,3 dB | Quá nhỏ, gần như không nghe thấy |
  | Sau đó | 0,575 | -4,8 dB | Rõ |

  Sóng âm lớn hơn 0,575 / 0,054 ≈ 10,6 lần, tức tăng 20,5 dB.
- **Mức nên đạt:** 0,1 tới 0,9. Đây là khoảng ước lượng để chỉnh micro, chưa đo ảnh hưởng tới độ chính xác khi nhận giọng nói.
- **Vì sao chọn:** chỉ cần một phép tính và cho ngay một con số để so sánh các micro. Mức trung bình phản ánh độ to cả đoạn tốt hơn, nhưng bị kéo xuống bởi những lúc im lặng và không cho biết tiếng có bị rè hay không.
- **Giới hạn:** một tiếng động mạnh cũng làm mức này cao, nên vẫn phải nghe lại. Chạm 1,0 thì phần vượt quá bị cắt mất, gọi là rè, và không khôi phục được.
