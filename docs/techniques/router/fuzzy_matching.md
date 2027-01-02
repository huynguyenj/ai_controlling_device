# So khớp gần đúng

- **Dùng ở:** `_find_by_alias` và `MIN_MATCH_SCORE` trong `prototype/router.py`
- **Vấn đề:** máy nghe lệch một chút, ví dụ "vi ét cốc" thay vì "vi ét cốt", thì vẫn phải hiểu là VS Code.
- **Cách làm:** `fuzz.ratio` của RapidFuzz chấm điểm giống nhau từ 0 tới 100. Nó tìm chuỗi ký tự chung dài nhất theo đúng thứ tự, không cần liền nhau:

  ```
  điểm = 2 × số ký tự chung / (độ dài chuỗi 1 + độ dài chuỗi 2) × 100
  ```
- **Ví dụ:** ngưỡng chấp nhận là 80.

  | Nghe được | So với | Ký tự chung | Điểm | Kết quả |
  |---|---|---|---|---|
  | vi ét cốc | vi ét cốt | 8 | 2 × 8 / (9 + 9) × 100 = 88,9 | Nhận |
  | powershell | chrome | 2 | 2 × 2 / (10 + 6) × 100 = 25 | Từ chối |
- **Vì sao chọn:** nhanh, không cần mạng, và cho ra con số rõ ràng để đặt ngưỡng. Không cần liệt kê hết mọi cách nghe sai.
- **Giới hạn:** chỉ so mặt chữ, không hiểu cách phát âm hay ý nghĩa. Từ càng ngắn thì sai một chữ càng mất nhiều điểm. Ngưỡng 80 là tạm thời, sẽ đo lại bằng giọng thật ở giai đoạn 1.
