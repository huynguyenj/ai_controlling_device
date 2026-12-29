# Kiến trúc

Các mô-đun, đường đi của dữ liệu và quy ước giữa chúng. Đọc trước khi tạo mô-đun mới, nối các mô-đun, hoặc sửa luồng xử lý.

```
audio -> stt -> router -> guard -> actions -> tts
                  |         ^
                  +-> brain-+      (câu router không khớp)
                        |
                        +-> web    (chỉ khi có mạng)
habits: chạy riêng, đọc ActivityWatch, gửi đề xuất qua guard
```

Mũi tên là **đường đi của dữ liệu**, không phải quan hệ import. `pipeline.py` nhận kết quả của từng mô-đun rồi chuyển cho mô-đun tiếp theo.

**Định nghĩa hành động chỉ có một nơi:** tên, tham số, mô tả và mức rủi ro của mỗi hành động nằm trong `core/models/action_definition.py`. `actions`, `guard` và `brain` cùng đọc từ đó, không tự chép lại danh sách.

| Mô-đun | Nhiệm vụ |
|---|---|
| `audio` | Thu âm, phát âm thanh, cắt đoạn có tiếng nói |
| `stt` | Giọng nói thành chữ |
| `router` | Nhận câu gọi ("ê bro", "hey friend"...), khớp lệnh quen |
| `guard` | Kiểm tra quyền, hỏi lại, ghi nhật ký |
| `actions` | Thao tác trên Windows |
| `tts` | Đọc câu trả lời |
| `brain` | Chọn hành động cho câu router không khớp |
| `web` | Tìm và đọc trang web |
| `habits` | Tìm thói quen, tạo đề xuất |
| `ui` | Khay hệ thống, cửa sổ hiện câu nghe được và câu trả lời, hộp hỏi lại |

## Quy ước giữa các mô-đun

- Lệnh quen thuộc đi qua `router`, không gọi LLM.
- Tên ứng dụng, thư mục và mẫu câu nằm trong `config/`, không viết cứng trong code.
- Mỗi mô-đun có giao diện rõ ràng, không gọi thẳng thư viện của mô-đun khác.
- Thứ tự ưu tiên khi điều khiển máy: API hệ điều hành, rồi pywinauto, cuối cùng mới giả lập chuột và phím.
- Giữ model đã nạp trong bộ nhớ, không nạp lại cho từng lệnh.
- Không nghe trong lúc TTS đang đọc.
- Viết test cho `router` và `guard`. Test không được thật sự tắt máy hay xóa file.

## Luồng chạy song song

Ứng dụng là một tiến trình có số luồng cố định. Các luồng chỉ trao đổi qua `queue.Queue` hoặc Qt signal, không cùng sửa một biến.

| Luồng | Làm gì | Không được làm |
|---|---|---|
| Luồng chính | Giao diện PySide6 | Chạy model, gọi mạng, đọc file lớn |
| Thu âm | sounddevice đưa âm thanh vào hàng đợi | Xử lý âm thanh ngay trong callback |
| Phím nóng | pynput báo giữ và thả phím | Làm việc khác |
| Xử lý | VAD, STT, `router`, `brain`, `web`, `guard`, `actions`, **từng câu một** | Chạm trực tiếp vào giao diện |
| Đọc | Tạo và phát giọng nói | Quyết định nội dung |

- Cập nhật giao diện từ luồng khác chỉ qua Qt signal.
- Chờ xác nhận hành động nguy hiểm là một **trạng thái** của `pipeline`, không phải đoạn code đứng chờ. Nếu luồng xử lý đứng chờ thì nó không nghe được câu "đồng ý".
- Mọi hàng đợi có giới hạn. Âm thanh bị đầy thì bỏ đoạn cũ nhất và ghi log.
- Mọi lần gọi LLM, web đều có thời gian chờ tối đa. Kết quả của lệnh đã bị hủy thì bỏ, nhận biết bằng `command_id`.
- pycaw và pywinauto dùng COM của Windows, cần khởi tạo trong đúng luồng gọi và có thể xung đột với Qt. Kiểm tra điều này đầu tiên ở việc 2.4 và 2.5 (chưa thử).

## Khi một phần bị lỗi

Nguyên tắc: một phần hỏng không làm sập cả ứng dụng, và người dùng luôn biết phần nào đang không dùng được.

| Phần lỗi | Ứng dụng làm gì |
|---|---|
| File cấu hình sai | Không khởi động. Báo đúng dòng và giá trị sai |
| Model STT không nạp được | Vẫn mở giao diện, báo không nghe được lệnh |
| Micro mất kết nối | Báo trên màn hình, thử lại mỗi 5 giây |
| TTS lỗi | Chỉ hiện chữ |
| Ollama không chạy hoặc quá thời gian | Lệnh quen vẫn chạy, câu lạ trả lời "Tôi chưa hiểu lệnh này" |
| Mất mạng, SearXNG lỗi | Trả lời bằng kiến thức sẵn có, báo có thể đã cũ |
| ActivityWatch không chạy | Tắt đề xuất, phần khác bình thường |
| Một hành động lỗi | Báo lý do, quay lại chờ lệnh |
| `guard` lỗi | **Từ chối hành động.** Không bao giờ cho qua |

## Khởi động và tắt

- **Khởi động:** cấu hình, log, giao diện, rồi nạp model ở luồng xử lý, mở micro **sau cùng**. Giao diện hiện trạng thái "đang chuẩn bị" cho tới khi nghe được.
- **Tắt:** đóng micro trước, hủy việc đang chờ, dừng giọng đọc, đợi các luồng tối đa 5 giây, rồi thoát.
- Chỉ cho chạy một bản ứng dụng cùng lúc.

## Lệnh và trường hợp không hiểu

Trước giai đoạn 4 chưa có `brain`: câu không khớp thì trả lời "Tôi chưa hiểu lệnh này". Từ giai đoạn 4, khi Ollama không chạy cũng trả lời như vậy, các lệnh quen vẫn phải hoạt động.

10 lệnh tạm thời: mở ứng dụng, đóng ứng dụng, chuyển cửa sổ, đặt âm lượng, tắt/bật tiếng, dừng/phát nhạc, mở thư mục, chụp màn hình, khóa máy, tắt máy (hỏi lại).

## Thói quen

Đề xuất thói quen: dùng thống kê, không dùng LLM để tìm quy luật. Cần ít nhất 10 ngày dữ liệu và độ lặp lại từ 70%, tối đa 2 đề xuất mỗi ngày.
