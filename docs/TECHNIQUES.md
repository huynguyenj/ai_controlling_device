# Kỹ thuật và phép tính

Mục lục và quy tắc ghi cho các kỹ thuật, phép tính không hiển nhiên đang dùng trong dự án. Mỗi kỹ thuật là một file riêng trong `docs/techniques/`, giải thích nó là gì, tính thế nào và vì sao chọn. Viết cho người biết lập trình cơ bản nhưng chưa biết về âm thanh hay xử lý ngôn ngữ.

Lý do chọn thư viện nằm ở `docs/TECH_STACK.md`, cách cài ở `docs/SETUP.md`.

## Mục lục

Chỉ mở file cần đọc, không đọc cả thư mục.

| Chức năng | Kỹ thuật | Trả lời câu hỏi |
|---|---|---|
| `audio` | [Tần số lấy mẫu 16 kHz](techniques/audio/sampling_rate.md) | Vì sao thu âm ở 16 kHz mà không phải 8 hay 48? |
| `audio` | [Tính số mẫu và dung lượng](techniques/audio/sample_count.md) | 5 giây âm thanh là bao nhiêu mẫu, nặng bao nhiêu? |
| `audio` | [Thu một kênh](techniques/audio/mono_channel.md) | Vì sao chỉ thu một kênh, `[:, 0]` làm gì? |
| `audio` | [Biên độ và mức to nhất](techniques/audio/amplitude_and_peak.md) | Làm sao biết micro thu quá nhỏ hay bị rè? |
| `router` | [Chuẩn hóa Unicode tiếng Việt](techniques/router/unicode_normalization.md) | Vì sao hai chữ nhìn giống nhau mà so sánh lại khác? |
| `router` | [So khớp gần đúng](techniques/router/fuzzy_matching.md) | Nghe lệch một chữ thì làm sao vẫn hiểu đúng? |
| `core` | [Tìm số dòng trong file TOML](techniques/core/toml_line_lookup.md) | Làm sao báo đúng dòng cấu hình bị sai? |
| `core` | [Xoay vòng file log](techniques/core/log_rotation.md) | Làm sao để log không làm đầy ổ đĩa? |
| `project` | [Đọc code bằng cây cú pháp](techniques/project/syntax_tree_check.md) | Test phát hiện import sai quy tắc bằng cách nào? |

## Cách tổ chức

```
docs/techniques/<chức năng>/<tên_kỹ_thuật>.md
```

- **Thư mục** trùng tên chức năng trong `src/assistant`, nên đọc code ở đâu thì tìm giải thích ở đó. Dùng `project` cho kỹ thuật của cả dự án hoặc của test.
- **Tên file** viết bằng tiếng Anh, `snake_case`, nói tên kỹ thuật, ví dụ `fuzzy_matching.md`. Không đặt chung chung như `notes.md`, `math.md`.
- Mỗi file **một kỹ thuật**. Kỹ thuật dùng ở nhiều chức năng thì đặt ở nơi dùng đầu tiên, chỗ khác dẫn link tới.
- Chỉ tạo thư mục khi có kỹ thuật đầu tiên của chức năng đó.

## Quy tắc ghi

**Phải ghi khi** code có công thức, thuật toán, ngưỡng số, hoặc cách làm mà người đọc sẽ hỏi "vì sao lại thế?". Không ghi cú pháp Python thông thường hay phép tính đọc là hiểu.

- Chỉ ghi kỹ thuật **đã có trong code**. Không viết trước cho giai đoạn sau.
- Thêm, đổi tên hoặc xóa file thì sửa luôn bảng mục lục ở trên.
- Ghi cùng nhánh với code. Đổi kỹ thuật hoặc con số thì sửa file cũ, bỏ kỹ thuật thì xóa file đó.
- Ví dụ phải có số cụ thể và đã tính lại. Số đo thì ghi ngày đo, số ước lượng thì ghi rõ là ước lượng.
- Docstring trong code chỉ giữ lý do ngắn gọn. Phần giải thích dài nằm ở đây.

Mẫu cho mỗi file:

```
# <Tên kỹ thuật>

- **Dùng ở:** <file và tên hàm hoặc hằng số>
- **Vấn đề:** <cần giải quyết việc gì>
- **Cách làm:** <giải thích bằng lời thường, kèm công thức nếu có>
- **Ví dụ:** <đầu vào, phép tính, kết quả>
- **Vì sao chọn:** <so với cách khác>
- **Giới hạn:** <khi nào sai hoặc không dùng được>
```
