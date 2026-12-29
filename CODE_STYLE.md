# Quy tắc viết code

Áp dụng cho toàn bộ dự án. Đọc cùng `CLAUDE.md`. Khi hai file mâu thuẫn, `CLAUDE.md` được ưu tiên.

**Ngôn ngữ:** tên biến, hàm, lớp, file viết bằng tiếng Anh. Comment, docstring và câu hiển thị cho người dùng viết bằng tiếng Việt có dấu.

## 1. Cấu trúc thư mục

Code chia theo chức năng, trong mỗi chức năng chia tiếp theo nhóm việc: `src/assistant/<chức năng>/<nhóm việc>/<file>.py`. Các chức năng không import lẫn nhau, chỉ `pipeline.py` nối chúng lại. **Trước khi tạo, chuyển hoặc tách file, đọc `docs/PROJECT_STRUCTURE.md`.**

## 2. Đặt tên

| Loại | Kiểu | Ví dụ |
|---|---|---|
| File, thư mục | `snake_case` | `app_name_matcher.py` |
| Biến, hàm, tham số | `snake_case` | `spoken_text`, `match_command` |
| Lớp | `PascalCase`, là danh từ | `CommandRouter` |
| Hằng số | `UPPER_SNAKE_CASE` | `MIN_MATCH_SCORE` |
| Nội bộ trong file hoặc lớp | thêm `_` ở đầu | `_normalize_text` |
| Lỗi | `PascalCase`, kết thúc bằng `Error` | `ActionNotAllowedError` |
| Hàm test | `test_<tình huống>_<kết quả>` | `test_unknown_app_returns_none` |

**Biến nói rõ nó chứa gì**

| Không nên | Nên | Vì sao |
|---|---|---|
| `t`, `data`, `tmp` | `spoken_text`, `audio_samples` | Biết ngay nội dung |
| `timeout` | `timeout_seconds` | Có đơn vị |
| `size` | `size_bytes` | Có đơn vị |
| `flag`, `status` | `is_listening`, `has_wake_word` | Đọc như câu hỏi đúng/sai |
| `app` (danh sách) | `allowed_apps` | Danh sách dùng số nhiều |
| `dict1` | `command_by_phrase` | `giá_trị_by_khóa` cho dict |
| `not_disabled` | `is_enabled` | Tránh phủ định kép |

**Hàm bắt đầu bằng động từ**

| Động từ | Ý nghĩa |
|---|---|
| `get_` | Lấy thứ có sẵn, không tốn kém |
| `load_`, `fetch_` | Đọc từ ổ đĩa; lấy qua mạng |
| `find_` | Tìm, có thể trả về `None` |
| `is_`, `has_`, `can_` | Trả về `bool` |
| `parse_`, `build_` | Phân tích chuỗi; tạo đối tượng |
| `calculate_` | Tính toán, không có tác dụng phụ |

- Không viết tắt, trừ từ phổ biến trong dự án: `stt`, `tts`, `llm`, `vad`, `ui`, `url`.
- Biến một chữ cái chỉ dùng cho chỉ số trong vòng lặp rất ngắn.
- Một khái niệm chỉ có một tên. Đã gọi là `command` thì không đổi thành `order` hay `instruction` ở chỗ khác.

## 3. Hàm và dữ liệu

- Một hàm làm một việc và làm đúng như tên gọi.
- Trả về sớm khi gặp trường hợp không hợp lệ, tránh `if` lồng quá 3 tầng.
- Mọi hàm đều khai báo kiểu cho tham số và giá trị trả về.
- Từ 3 giá trị đi cùng nhau trở lên thì dùng `dataclass`, không dùng tuple hay dict rời.
- Không viết số hoặc chuỗi khó hiểu giữa code. Đặt thành hằng số có tên, kèm lý do chọn giá trị đó.
- Giá trị người dùng có thể muốn đổi thì nằm trong `config/`, không phải hằng số.
- Tách phần tính toán khỏi phần tác động lên máy, để test được phần tính toán mà không thật sự mở ứng dụng hay tắt máy.

## 4. Comment và docstring

### Khi nào phải comment

| Mức độ | Dấu hiệu | Yêu cầu |
|---|---|---|
| Đơn giản | Đọc tên là hiểu | Không comment |
| Trung bình | Có nhiều nhánh, công thức, regex, ngưỡng, xử lý thời gian hoặc bất đồng bộ | Docstring + comment cho từng bước và biến quan trọng |
| Phức tạp | Có thuật toán, nhiều trạng thái, nhiều luồng, hoặc cách làm không hiển nhiên | Như trên + phần giải thích thuật toán trong docstring |

### Docstring của logic phức tạp gồm

1. **Vấn đề:** hàm giải quyết việc gì.
2. **Cách làm:** các bước của thuật toán bằng lời thường.
3. **Lý do:** vì sao chọn cách này thay vì cách dễ nghĩ tới hơn.
4. **Ví dụ:** một đầu vào và kết quả cụ thể.
5. **Args / Returns / Raises:** ý nghĩa, đơn vị và trường hợp đặc biệt.

### Cách viết

- Giải thích **vì sao** và **ý nghĩa**, không dịch lại câu lệnh.
- Biến quan trọng: ghi nó đại diện cho gì, đơn vị và khoảng giá trị.
- Regex: ghi một câu khớp và một câu không khớp.
- Sửa code thì sửa luôn comment. Comment sai tệ hơn không có comment.
- Không để lại code cũ bị comment. Git đã lưu lịch sử.
- Việc chưa xong ghi `# TODO(giai đoạn N): ...`, nói rõ cần làm gì.

```python
# Không nên: lặp lại câu lệnh
count = count + 1  # tăng count lên 1

# Nên: nói lý do
# Bỏ khối đầu tiên vì micro thường có tiếng "bụp" khi vừa mở.
audio_blocks = audio_blocks[1:]
```

### Ví dụ mẫu

```python
from collections import defaultdict
from datetime import date, datetime

# Dưới 10 ngày, một việc tình cờ lặp lại vài lần rất dễ bị nhầm là thói quen.
MIN_OBSERVED_DAYS = 10

# Việc xảy ra trong ít nhất 70% số ngày mới được coi là thói quen.
MIN_REPEAT_RATE = 0.7

# Gom theo khung 30 phút vì hiếm ai mở ứng dụng đúng cùng một phút mỗi ngày.
SLOT_MINUTES = 30


def find_daily_habits(
    app_openings: list[tuple[str, datetime]],
    observed_days: set[date],
) -> dict[tuple[str, int], float]:
    """Tìm những ứng dụng thường được mở vào cùng một khung giờ.

    Vấn đề:
        Từ lịch sử mở ứng dụng, tìm việc lặp lại đủ đều để đáng đề xuất.

    Cách làm:
        1. Chia một ngày thành 48 khung, mỗi khung 30 phút.
        2. Với mỗi cặp (ứng dụng, khung), ghi lại những NGÀY có mở.
        3. Tỷ lệ lặp lại = số ngày có mở / số ngày có dùng máy.
        4. Giữ lại các cặp đạt từ MIN_REPEAT_RATE.

    Lý do:
        Đếm số ngày thay vì số lần mở. Nếu đếm số lần, mở Chrome 20 lần
        trong một buổi sáng sẽ bị nhầm thành thói quen hằng ngày.

    Ví dụ:
        Mở VS Code lúc 8:30-8:59 trong 9/10 ngày -> {("vscode", 17): 0.9}

    Args:
        app_openings: Danh sách (tên ứng dụng, giờ địa phương lúc mở).
        observed_days: Những ngày người dùng có dùng máy. Ngày nghỉ không
            nằm trong đây để không làm giảm tỷ lệ lặp lại.

    Returns:
        Dict từ (tên ứng dụng, số thứ tự khung 0-47) tới tỷ lệ 0.0-1.0.
        Rỗng nếu chưa đủ dữ liệu.
    """
    if len(observed_days) < MIN_OBSERVED_DAYS:
        return {}

    # Dùng set để nhiều lần mở trong cùng một ngày chỉ được tính một lần.
    opened_days_by_habit: dict[tuple[str, int], set[date]] = defaultdict(set)

    for app_name, opened_at in app_openings:
        if opened_at.date() not in observed_days:
            continue

        # Đổi giờ thành số thứ tự khung. Ví dụ 8:45 = phút 525 -> khung 17.
        minute_of_day = opened_at.hour * 60 + opened_at.minute
        slot_index = minute_of_day // SLOT_MINUTES
        opened_days_by_habit[(app_name, slot_index)].add(opened_at.date())

    repeat_rate_by_habit = {
        habit: len(opened_days) / len(observed_days)
        for habit, opened_days in opened_days_by_habit.items()
    }
    return {
        habit: repeat_rate
        for habit, repeat_rate in repeat_rate_by_habit.items()
        if repeat_rate >= MIN_REPEAT_RATE
    }
```

## 5. Xử lý lỗi và log để dễ debug

- Không dùng `except:` trống, không nuốt lỗi bằng `pass`. Bắt đúng loại lỗi và xử lý ở nơi biết phải làm gì.
- Thông báo lỗi nêu việc đang làm và giá trị gây lỗi: `Không mở được ứng dụng 'chrome': không tìm thấy file chạy`.
- Người dùng nghe câu ngắn, dễ hiểu. Chi tiết kỹ thuật ghi vào log.
- Mỗi file dùng `logger = logging.getLogger(__name__)`, không dùng `print`. Tên logger cho biết lỗi thuộc chức năng nào.
- Mỗi câu lệnh có một `command_id` đi qua mọi bước, để lọc log theo từng lệnh.
- Ghi thời gian chạy của từng bước theo mili giây để tìm chỗ chậm.
- **Không ghi vào log:** câu nói bị bỏ qua vì không gọi trợ lý, âm thanh, nội dung file, mật khẩu.

## 6. Kiểm thử

- File test nằm ở đường dẫn tương ứng với file được test, gồm cả thư mục nhỏ.
- Mỗi test kiểm tra một hành vi, chia ba phần: chuẩn bị, thực hiện, kiểm tra.
- Sửa lỗi thì viết trước một test tái hiện lỗi đó.
- Thay các hành động thật như tắt máy, xóa file, mở ứng dụng bằng bản giả lập.

## 7. Cấu hình công cụ

Thêm vào `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
target-version = "py313"

[tool.ruff.lint]
select = [
    "E", "F", "I",          # lỗi cơ bản, thứ tự import
    "N",                    # quy tắc đặt tên
    "ANN",                  # khai báo kiểu
    "B", "SIM", "UP",       # lỗi dễ gặp, code rườm rà, cú pháp cũ
    "C90",                  # độ phức tạp
    "ERA",                  # code cũ bị comment
    "BLE", "S110",          # bắt lỗi quá rộng, nuốt lỗi
    "S602", "S604", "S605", # chạy lệnh qua shell
    "T20",                  # dùng print
]

[tool.ruff.lint.mccabe]
max-complexity = 10
```

## 8. SOLID trong dự án này

| Nguyên tắc | Nghĩa là | Áp dụng |
|---|---|---|
| **S** – một trách nhiệm | Mỗi lớp, file chỉ có một lý do để sửa | `router` hiểu lệnh, `guard` xét quyền, `actions` thực hiện. Không gộp |
| **O** – mở rộng, ít sửa code cũ | Thêm mới bằng cách thêm file hoặc cấu hình | Thêm hành động là thêm một định nghĩa và một hàm, không nối dài chuỗi `if/elif` |
| **L** – thay thế được | Các bản cùng giao diện phải cư xử như nhau | Mọi engine STT đều trả về chuỗi rỗng khi không nghe thấy gì, không có bản nào trả về `None` |
| **I** – giao diện nhỏ | Nơi dùng chỉ thấy những gì nó cần | Giao diện STT chỉ có `transcribe`, không kèm hàm nạp model hay cấu hình |
| **D** – phụ thuộc vào giao diện | Nhận phụ thuộc từ bên ngoài, không tự tạo bên trong | `Transcriber` nhận engine qua `__init__`, `main.py` quyết định dùng engine nào |

```python
from typing import Protocol


class SpeechToText(Protocol):
    """Đổi âm thanh thành chữ. Trả về chuỗi rỗng khi không có tiếng nói."""

    def transcribe(self, audio_samples: list[float]) -> str: ...


class Transcriber:
    """Nhận engine từ bên ngoài, nên đổi engine không phải sửa lớp này."""

    def __init__(self, engine: SpeechToText) -> None:
        self._engine = engine

    def get_spoken_text(self, audio_samples: list[float]) -> str:
        return self._engine.transcribe(audio_samples).strip()


class FakeSpeechToText:
    """Bản giả lập cho test, không cần model thật."""

    def transcribe(self, audio_samples: list[float]) -> str:
        return " mở chrome " if audio_samples else ""
```

**Giới hạn, để không làm phức tạp quá mức**
- Chỉ tạo `Protocol` khi có từ hai bản thay thế, hoặc khi phần thật khó chạy trong test: micro, model, LLM, mạng, thao tác Windows. Đặt trong `core/interfaces/`.
- Không tạo lớp cha, factory hay lớp trung gian "để sau này dùng".
- Ưu tiên hàm thường. Chỉ dùng lớp khi phải giữ trạng thái hoặc giữ phụ thuộc.
- Không dùng kế thừa để chia sẻ code, trừ các lớp lỗi. Muốn dùng lại thì tách hàm.

## 9. Một tình huống, một cách làm

Mục này giữ cho code giống nhau giữa các phiên. Gặp tình huống trong bảng thì làm đúng cách đã ghi, không chọn cách khác dù cách đó cũng đúng.

| Tình huống | Cách làm chuẩn |
|---|---|
| Dữ liệu đi giữa các chức năng | `@dataclass(frozen=True, slots=True)` trong `core/models/` |
| Đọc và kiểm tra cấu hình | Lớp pydantic trong `core/config/schemas.py`, truyền phần cần dùng vào `__init__` |
| Tập giá trị cố định | `StrEnum`, không dùng chuỗi rời |
| Không tìm thấy | Trả về `None`, kiểu trả về ghi rõ `X \| None` |
| Hành động thất bại theo cách lường trước được | Trả về `ActionResult` thất bại kèm lý do |
| Lỗi không lường trước | Ném lớp con của `AssistantError`, dùng `raise ... from error`. Chỉ `pipeline.py` (khi đang chạy) và `main.py` (khi khởi động) bắt và báo người dùng |
| Truyền phụ thuộc | Qua `__init__`. Không dùng biến toàn cục, không dùng singleton |
| Nơi tạo và lắp ráp đối tượng | Chỉ trong `main.py` |
| Đường dẫn file | `pathlib.Path` |
| Gọi HTTP | `httpx` với `timeout` ghi rõ |
| Chạy song song | Theo bảng luồng trong `docs/ARCHITECTURE.md`, không tự tạo thêm luồng. Không dùng `asyncio` |
| Ghi log | `logger = logging.getLogger(__name__)`, kèm `command_id` |
| Giả lập trong test | Lớp `Fake...` viết tay theo `Protocol`. Chỉ dùng `monkeypatch` khi không có cách khác |
| Dữ liệu thử nhiều trường hợp | `pytest.mark.parametrize` |
| Thứ tự trong file | docstring, import, hằng số, kiểu dữ liệu, phần công khai, phần nội bộ `_` |

Gặp tình huống chưa có trong bảng và có nhiều cách làm: xem code đã có làm thế nào rồi làm theo. Chưa có tiền lệ thì chọn một cách, nêu trong báo cáo và đề xuất thêm vào bảng.

### Code mẫu của dự án

Trước khi viết file mới, **mở file mẫu cùng loại và làm theo** cách đặt tên, bố cục, comment và test của nó. Khi một việc lớn xong và chủ dự án đã duyệt, AI đề xuất file tiêu biểu để thêm vào đây. Mỗi loại chỉ giữ một file mẫu.

| Khi viết | Làm theo |
|---|---|
| (chưa có, thêm từ giai đoạn 1) | |

Code cũ khác với bảng trên thì không âm thầm viết theo cả hai kiểu. Báo cho chủ dự án và đề xuất một nhánh `refactor/...`.

## 10. Kiểm tra trước khi báo hoàn thành

- [ ] `uv run ruff check .` và `uv run ruff format --check .` không báo lỗi
- [ ] `uv run pytest` đạt
- [ ] Tên biến, hàm hiểu được mà không cần hỏi lại
- [ ] File nằm đúng chức năng và đúng thư mục nhỏ theo `docs/PROJECT_STRUCTURE.md`
- [ ] Làm đúng cách chuẩn ở mục 9 và giống file mẫu cùng loại
- [ ] Không tạo lớp hay giao diện thừa (mục 8)
- [ ] Logic trung bình và phức tạp có comment theo mục 4
- [ ] Sơ đồ liên quan đã được cập nhật theo `DIAGRAMS.md`
- [ ] Việc đã xong được tick trong `PROGRESS.md`
- [ ] Không còn code thử, `print`, hay comment đã lỗi thời
