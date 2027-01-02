# Kỹ thuật và phép tính

Giải thích các kỹ thuật và phép tính không hiển nhiên đang dùng trong dự án: nó là gì, tính thế nào, và vì sao chọn cách này. Viết cho người biết lập trình cơ bản nhưng chưa biết về âm thanh hay xử lý ngôn ngữ.

Lý do chọn thư viện nằm ở `docs/TECH_STACK.md`, cách cài ở `docs/SETUP.md`.

## Quy tắc ghi

**Phải ghi khi** code có công thức, thuật toán, ngưỡng số, hoặc cách làm mà người đọc sẽ hỏi "vì sao lại thế?". Không ghi cú pháp Python thông thường hay phép tính đọc là hiểu.

- Chỉ ghi kỹ thuật **đã có trong code**. Không viết trước cho giai đoạn sau.
- Ghi cùng nhánh với code. Đổi kỹ thuật hoặc con số thì sửa mục cũ, bỏ kỹ thuật thì xóa mục đó.
- Ví dụ phải có số cụ thể và đã tính lại. Số đo thì ghi ngày đo, số ước lượng thì ghi rõ là ước lượng.
- Docstring trong code chỉ giữ lý do ngắn gọn. Phần giải thích dài nằm ở đây.
- File quá 400 dòng thì đề xuất tách theo chủ đề.

Mẫu cho mỗi mục:

```
### <Tên kỹ thuật>
- **Dùng ở:** <file và tên hàm hoặc hằng số>
- **Vấn đề:** <cần giải quyết việc gì>
- **Cách làm:** <giải thích bằng lời thường, kèm công thức nếu có>
- **Ví dụ:** <đầu vào, phép tính, kết quả>
- **Vì sao chọn:** <so với cách khác>
- **Giới hạn:** <khi nào sai hoặc không dùng được>
```

## Mục lục

| Chủ đề | Kỹ thuật |
|---|---|
| Âm thanh | Tần số lấy mẫu 16 kHz, tính số mẫu, một kênh, biên độ và mức to nhất |
| Xử lý chữ | Chuẩn hóa Unicode, so khớp gần đúng |
| Code và cấu hình | Tìm số dòng trong TOML, đọc code bằng cây cú pháp, xoay vòng file log |

## Âm thanh

### Tần số lấy mẫu 16 kHz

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

### Tính số mẫu và dung lượng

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

### Thu một kênh

- **Dùng ở:** `channels=1` và `recording[:, 0]` trong `record_audio`
- **Vấn đề:** nhiều micro báo có hai kênh trái và phải, trong khi model chỉ nhận một.
- **Cách làm:** yêu cầu một kênh ngay khi thu. `sounddevice` luôn trả về bảng hai chiều `(số mẫu, số kênh)`, nên lấy cột đầu tiên để được mảng một chiều:

  ```
  (80.000, 1)  --[:, 0]-->  (80.000,)
  ```
- **Vì sao chọn:** hai kênh chỉ giúp biết âm đến từ phía nào, không giúp hiểu nội dung, mà dữ liệu gấp đôi.

### Biên độ và mức to nhất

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
- **Giới hạn:** một tiếng động mạnh cũng làm mức này cao, nên vẫn phải nghe lại. Chạm 1,0 thì phần vượt quá bị cắt mất, gọi là rè, và không khôi phục được.

## Xử lý chữ

### Chuẩn hóa Unicode tiếng Việt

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

### So khớp gần đúng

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

## Code và cấu hình

### Tìm số dòng trong file TOML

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

### Đọc code bằng cây cú pháp

- **Dùng ở:** `find_import_violations` trong `tests/test_import_rules.py`
- **Vấn đề:** cần tự động phát hiện chức năng này import chức năng kia trái quy tắc.
- **Cách làm:** thư viện `ast` có sẵn của Python đổi code thành cây, mỗi lệnh là một nút. Duyệt cây, lấy ra các nút import rồi đối chiếu với quy tắc.
- **Ví dụ:** `from assistant.guard import ActionGuard` thành nút `ImportFrom` có `module = "assistant.guard"`. File thuộc `router` nên bị báo lỗi.
- **Vì sao chọn:** tìm bằng chuỗi hay regex dễ nhầm với comment và chuỗi ký tự có chữ "import". `ast` hiểu đúng cấu trúc, và không chạy code đang kiểm tra.
- **Giới hạn:** không thấy được import tạo lúc chạy như `importlib.import_module(...)`.

### Xoay vòng file log

- **Dùng ở:** `MAX_FILE_BYTES`, `BACKUP_FILE_COUNT` trong `src/assistant/core/diagnostics/log_setup.py`
- **Vấn đề:** ứng dụng chạy cả ngày, log ghi mãi sẽ đầy ổ đĩa.
- **Cách làm:** file đạt 1 MB thì đổi tên thành `.1`, file `.1` cũ thành `.2`, cứ thế tiếp. File cũ nhất bị xóa.

  ```
  dung lượng tối đa = (1 file đang ghi + 3 file cũ) × 1 MB = 4 MB
  ```
- **Vì sao chọn:** có sẵn trong Python và luôn giới hạn được dung lượng. Chia file theo ngày thì một ngày lỗi nhiều vẫn có thể ghi rất lớn.
- **Giới hạn:** lỗi xảy ra đã lâu có thể không còn trong log.
