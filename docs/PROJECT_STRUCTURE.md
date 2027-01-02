# Cấu trúc thư mục

Cây thư mục, cách chia và quy tắc import. Đọc trước khi tạo, chuyển hoặc tách file.

## Thư mục gốc

```
src/assistant/   # mỗi mô-đun là một thư mục, bên trong chia thư mục nhỏ theo nhóm việc, xem bên dưới
docs/            # tài liệu cho từng chủ đề, docs/diagrams/ chứa sơ đồ,
                 # docs/techniques/ giải thích kỹ thuật, mỗi kỹ thuật một file
config/          # ứng dụng, thư mục, mẫu câu, tên gọi khác
tests/           # cùng cấu trúc với src/assistant
tests/voice/     # 100 câu ghi âm thử, không commit
```

## Cấu trúc theo chức năng

Chia theo hai cấp: **thư mục lớn** là một chức năng, **thư mục nhỏ** bên trong gom các file cùng giải quyết một việc. Khi có lỗi, đi từ chức năng tới nhóm việc rồi tới file.

```
src/assistant/
├── main.py                        # tạo, lắp ráp và khởi động các phần, không chứa logic
├── pipeline.py                    # nối các chức năng: nghe -> hiểu -> kiểm tra -> làm -> đọc
│
├── core/                          # PHẦN DÙNG CHUNG
│   ├── config/
│   │   ├── loader.py              # đọc file TOML
│   │   └── schemas.py             # kiểm tra cấu hình hợp lệ
│   ├── models/
│   │   ├── command.py             # kiểu dữ liệu Command
│   │   ├── action_definition.py   # tên, tham số, mô tả, mức rủi ro của từng hành động
│   │   ├── action_result.py       # kiểu dữ liệu ActionResult
│   │   └── response.py            # phản hồi: phần để đọc và phần để hiện
│   ├── interfaces/                # các Protocol: speech_to_text.py, text_to_speech.py...
│   └── diagnostics/
│       ├── errors.py              # AssistantError và các lớp lỗi con
│       ├── log_setup.py
│       └── step_timer.py          # đo thời gian từng bước
│
├── audio/                         # ÂM THANH
│   ├── recording/
│   │   ├── microphone.py          # thu âm từ micro
│   │   └── push_to_talk.py        # giữ phím để nói
│   ├── detection/
│   │   ├── voice_activity.py      # phát hiện tiếng nói
│   │   └── utterance_splitter.py  # cắt thành từng câu
│   └── playback/
│       └── player.py
│
├── stt/                           # GIỌNG NÓI THÀNH CHỮ
│   ├── transcriber.py             # cửa vào của chức năng
│   ├── engines/
│   │   └── viet_asr_engine.py
│   └── cleanup/
│       └── transcript_cleaner.py  # bỏ kết quả rỗng, chuẩn hóa chữ
│
├── router/                        # HIỂU LỆNH QUEN
│   ├── command_router.py          # cửa vào của chức năng
│   ├── wake_word/
│   │   ├── wake_word_detector.py  # nhận câu gọi "ê bro", "hey friend"...
│   │   └── conversation_session.py # nghe tiếp sau khi được gọi, tự hết giờ
│   └── matching/
│       ├── phrase_patterns.py     # mẫu câu lệnh
│       └── app_name_matcher.py    # sửa tên ứng dụng bị nghe lệch
│
├── guard/                         # KIỂM TRA AN TOÀN
│   ├── action_guard.py            # cửa vào của chức năng
│   ├── permissions/
│   │   ├── allowed_actions.py     # hành động nào đang được bật
│   │   ├── risk_rules.py          # dựa vào mức rủi ro để quyết định hỏi lại
│   │   └── argument_rules.py      # kiểm tra tham số với config
│   ├── confirmation/
│   │   └── confirmation_request.py
│   └── audit/
│       └── audit_log.py           # nhật ký hành động
│
├── actions/                       # ĐIỀU KHIỂN MÁY
│   ├── action_registry.py         # cửa vào: danh sách hành động
│   ├── apps/
│   │   ├── app_launcher.py        # mở ứng dụng
│   │   ├── app_closer.py          # đóng ứng dụng
│   │   └── window_switcher.py     # chuyển cửa sổ
│   ├── media/
│   │   ├── volume.py              # âm lượng, tắt/bật tiếng
│   │   └── playback_keys.py       # dừng, phát nhạc
│   ├── files/
│   │   ├── folder_opener.py
│   │   └── recycle_bin.py         # chuyển file vào Thùng rác
│   └── system/
│       ├── screenshot.py
│       ├── screen_lock.py
│       └── shutdown.py
│
├── tts/                           # GIỌNG ĐỌC
│   ├── speaker.py                 # cửa vào của chức năng
│   ├── engines/
│   │   └── vieneu_engine.py
│   └── cache/
│       └── phrase_cache.py        # âm thanh tạo sẵn cho câu chào, câu cố định
│
├── brain/                         # LLM HIỂU CÂU LẠ
│   ├── assistant_brain.py         # cửa vào của chức năng
│   ├── llm/
│   │   ├── ollama_client.py
│   │   └── prompts.py
│   └── tools/
│       ├── tool_schemas.py        # đổi action_definition sang dạng LLM hiểu
│       └── tool_call_parser.py    # đọc và kiểm tra lựa chọn của LLM
│
├── web/                           # TÌM WEB
│   ├── web_answerer.py            # cửa vào của chức năng
│   ├── search/
│   │   ├── connectivity.py        # kiểm tra có mạng không
│   │   └── searxng_client.py
│   └── reading/
│       ├── page_reader.py         # tải và lọc nội dung trang
│       └── source_list.py         # danh sách nguồn kèm câu trả lời
│
├── habits/                        # HỌC THÓI QUEN
│   ├── habit_service.py           # cửa vào của chức năng
│   ├── collection/
│   │   └── activity_reader.py     # đọc dữ liệu ActivityWatch
│   ├── analysis/
│   │   ├── time_slots.py          # chia ngày thành khung giờ
│   │   └── pattern_finder.py      # tìm thói quen
│   ├── suggestions/
│   │   ├── suggestion_builder.py
│   │   └── suggestion_limits.py   # giới hạn số đề xuất, ẩn đề xuất bị từ chối
│   └── storage/
│       └── habit_store.py         # đọc, ghi, xóa dữ liệu SQLite
│
└── ui/                            # GIAO DIỆN
    ├── tray/
    │   └── tray_icon.py
    ├── overlay/
    │   ├── transcript_view.py     # câu máy nghe được, trạng thái đang nghe
    │   └── response_view.py       # nội dung câu trả lời
    └── dialogs/
        └── confirm_dialog.py

tests/                             # cùng cấu trúc với src/assistant
├── router/matching/test_app_name_matcher.py
└── guard/permissions/test_risk_rules.py
```

## Quy tắc chia thư mục

- **Tối đa hai cấp** dưới `src/assistant`: `chức_năng/nhóm_việc/file.py`. Sâu hơn sẽ khó tìm và đường dẫn import quá dài.
- **Thư mục nhỏ đặt tên theo việc nó làm:** `matching`, `permissions`, `analysis`. Không đặt theo loại code như `classes`, `functions`, và không dùng tên chung chung như `utils`, `helpers`, `common`, `misc`.
- **Ở gốc của chức năng chỉ có file "cửa vào"** và `__init__.py`. Các file còn lại nằm trong thư mục nhỏ. Riêng `core`, `audio`, `ui` không có cửa vào chung vì các nhóm bên trong độc lập với nhau.
- **Thêm thư mục nhỏ mới** khi có từ hai file cùng phục vụ một việc mà chưa có nhóm phù hợp. Nhóm đã có trong cây trên thì được phép chỉ có một file.
- **Tách thư mục nhỏ** khi nó có hơn khoảng 7 file hoặc chứa hai việc khác nhau.
- **Chỉ tạo khi cần.** Cây trên là đích đến. Không tạo sẵn file hay thư mục rỗng cho giai đoạn chưa làm.
- **Mỗi thư mục chứa code đều có `__init__.py`.** Cây trên lược bỏ các file này cho gọn.

## Quy tắc phụ thuộc

- Bên ngoài chỉ import từ gốc của chức năng, không import thẳng vào thư mục nhỏ. `__init__.py` của chức năng khai báo những gì bên ngoài được dùng:
  ```python
  # router/__init__.py
  from assistant.router.command_router import CommandRouter

  __all__ = ["CommandRouter"]
  ```
- Các chức năng không import lẫn nhau, chỉ import từ `core`. `pipeline.py` là nơi nối chúng lại: chức năng này cần chức năng khác thì `pipeline.py` truyền vào qua tham số. Dùng đường dẫn import đầy đủ, bắt đầu bằng `assistant.`.
- Riêng `main.py` được import mọi chức năng, vì nó tạo và lắp ráp chúng. `pipeline.py` nhận các phần đã tạo sẵn.
- `core` không import từ bất kỳ chức năng nào.
- Chỉ đưa vào `core` thứ đang được từ hai chức năng trở lên sử dụng, hoặc `Protocol` theo `CODE_STYLE.md` mục 8.
- Các quy tắc import trên được kiểm tra bằng test tự động (việc 0.3.4 trong `PROGRESS.md`).

## Độ lớn của file

- Một file, một việc. Nếu mô tả file phải dùng chữ "và" cho hai việc không liên quan, hãy tách.
- File quá 300 dòng hoặc hàm quá 40 dòng thì xem xét tách. Không tách chỉ để đạt con số.
