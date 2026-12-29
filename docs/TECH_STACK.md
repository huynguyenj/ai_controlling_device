# Công nghệ

Công nghệ đã chốt, cỡ model, và ghi chú khi dùng từng thư viện. Đọc trước khi cài, gọi hoặc thay một thư viện.

## Công nghệ đã chốt

Chốt ngày 18/12/2026. Toàn bộ ứng dụng viết bằng **Python 3.13** (chủ dự án đang dùng bản 3.13.3), chạy trong một tiến trình. Ollama, SearXNG và ActivityWatch chạy riêng.

| Phần | Công nghệ | Giấy phép | Lý do chọn |
|---|---|---|---|
| Ngôn ngữ | Python 3.13 | PSF | Đã cài trên máy của chủ dự án, mọi thư viện bên dưới đều cài được. Đặt `requires-python = ">=3.13,<3.14"` |
| Quản lý gói | uv, có `uv.lock` | MIT / Apache 2.0 | Khóa phiên bản cho cả dự án |
| Thu và phát âm thanh | sounddevice | MIT | Một thư viện cho cả hai chiều |
| Phát hiện tiếng nói | pysilero-vad | MIT | Silero VAD không kéo theo PyTorch |
| Giọng nói thành chữ | viet-asr | Apache 2.0 | Nhẹ, chạy CPU, model nằm sẵn trong gói |
| Khớp lệnh | RapidFuzz + `re` | MIT | Nhanh, sửa được tên nghe lệch |
| LLM | Ollama + Qwen3.5 | MIT, Apache 2.0 | Chạy local, hỗ trợ gọi hàm |
| Giọng đọc | VieNeu-TTS v3 Turbo (`vieneu`) | Apache 2.0 | Tiếng Việt, chạy CPU bằng ONNX |
| Điều khiển cửa sổ | pywinauto | BSD-3 | Bấm nút theo tên |
| Âm lượng | pycaw | MIT | Dùng API âm thanh của Windows |
| Chụp màn hình | PySide6 (`QScreen`) | LGPL-3.0 | Không cần thêm thư viện |
| Xóa vào Thùng rác | Send2Trash | BSD-3 | Khôi phục được |
| Phím nóng | pynput | LGPL-3.0 | Bắt được cả lúc giữ và lúc thả phím |
| Giao diện | PySide6 | LGPL-3.0 | Khay, cửa sổ nổi và hộp thoại trong một thư viện |
| Gọi HTTP | httpx | BSD-3 | Dùng cho SearXNG và ActivityWatch |
| Tìm web | SearXNG (Docker) | AGPL-3.0 | Miễn phí, không cần khóa API |
| Chạy SearXNG | Docker Desktop | Riêng của Docker | Miễn phí cho cá nhân và doanh nghiệp nhỏ. Công ty lớn phải trả phí, kiểm tra lại trước khi dùng trong công ty |
| Đọc trang web | trafilatura | Apache 2.0 | Lọc nội dung chính |
| Ghi thói quen | ActivityWatch | MPL-2.0 | Dữ liệu nằm trên máy |
| Lưu trữ | SQLite (`sqlite3`) | Public domain | Có sẵn trong Python |
| Cấu hình | TOML (`tomllib`) + pydantic | MIT | Dễ sửa tay, kiểm tra được lỗi |
| Kiểm thử, định dạng | pytest, ruff | MIT | |
| Đóng gói | PyInstaller | GPL-2.0 có ngoại lệ | Ngoại lệ cho phép phân phối ứng dụng đóng gói |

**Cỡ LLM:** `qwen3.5:9b` nếu GPU có từ 8 GB VRAM, còn lại dùng `qwen3.5:4b`. Tên model đặt trong `config/`. STT, TTS và VAD luôn chạy CPU để dành VRAM cho LLM.

**Khi nào được đổi công nghệ:** chỉ khi một phần không đạt điều kiện của giai đoạn sau khi đã tinh chỉnh, không cài được, hoặc có vấn đề giấy phép hay bảo mật. Khi đó, đưa số đo và phương án thay thế, rồi chờ chủ dự án đồng ý. Phương án dự phòng duy nhất đã định trước: STT dưới 90% ở giai đoạn 1 thì thử PhoWhisper qua faster-whisper.

**Không dùng:** openWakeWord (model cấm thương mại, chỉ có tiếng Anh), TEN-VAD (điều khoản bổ sung), gói `silero-vad` (kéo theo PyTorch), `aw-client` (một gói phụ thuộc không có bản cài sẵn), LangChain và các framework agent (không cần thiết).

## Ghi chú kỹ thuật

**Đã chạy thử ngày 20/12/2026 trên Linux, Python 3.13** (chưa thử trên Windows, chưa thử với giọng nói thật):
- viet-asr 0.1.0 nạp model ngay từ gói cài đặt, không tải thêm, chạy được với `VIETASR_OFFLINE=1`.
- Khởi tạo STT không có TEN-VAD:
  ```python
  p = (
      vietasr.Pipeline.new()
      .add("vad", {"backend": "silero"})
      .add("vietasr")
      .add("punctuation")
      .add("itn")
      .build()
  )
  text = p.transcribe(audio_float32_16khz).text
  ```
- Im lặng hoặc tiếng ồn có thể cho ra `"."`. Bỏ qua kết quả không có chữ cái hay chữ số.
- pysilero-vad nhận từng khối 1024 byte (512 mẫu, 16 kHz, 16-bit, mono) qua `process_chunk`, trả về xác suất 0–1.
- Các thư viện chạy chính cài được cùng nhau cho Windows 64-bit theo kết quả phân giải phụ thuộc.

**Lấy từ tài liệu, chưa chạy thử:**
- VieNeu-TTS: `Vieneu()`, `list_preset_voices()`, `infer(text, voice=...)`, `save(audio, path)`, `infer_stream`. Lần đầu cần mạng để tải model từ Hugging Face, sau đó đặt `HF_HUB_OFFLINE=1`.
- Ollama: API tại `http://localhost:11434`.
- SearXNG: phải thêm `json` vào `search.formats` trong `settings.yml`, nếu không sẽ bị lỗi 403. Chỉ mở ở `127.0.0.1`.
- ActivityWatch: gọi REST API tại `http://localhost:5600/api/0/` bằng httpx.
