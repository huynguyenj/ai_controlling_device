# Cài đặt và thiết lập

Cách cài lại từ đầu mọi thư viện, công cụ, model và dịch vụ bên thứ ba mà dự án dùng. Đọc khi cài máy mới, và cập nhật mỗi khi cài thêm thứ gì.

Lý do chọn, giấy phép và cách gọi trong code nằm ở `docs/TECH_STACK.md`, không chép lại ở đây.

## Quy tắc ghi

- Ghi ngay khi cài xong và kiểm tra chạy được, commit cùng nhánh với việc cần tới nó.
- Chỉ ghi bước đã thật sự làm. Bước lấy từ tài liệu mà chưa thử thì ghi rõ "chưa thử".
- Nâng phiên bản hoặc đổi thiết lập thì sửa mục cũ, không thêm mục mới. Gỡ bỏ thì xóa mục đó.
- Mỗi câu lệnh, tùy chọn, file cấu hình và thành phần đều phải ghi rõ **dùng để làm gì**, để người chưa biết công cụ đó vẫn hiểu mình đang chạy gì.
- Thư viện Python đã nằm trong `uv.lock` và không cần thiết lập gì thêm thì không cần mục riêng, vì `uv sync` cài lại được. Chỉ thêm một dòng vào bảng "Các thành phần" của khung dự án.
- Không ghi mật khẩu, khóa hay token. Chỉ ghi tên biến và nơi lấy.

Mẫu cho mỗi mục:

```
## <Tên>
- **Dùng cho:** <chức năng nào cần, từ giai đoạn nào>
- **Phiên bản:** <bản đã kiểm tra>, ngày <ngày/tháng/năm>
- **Tải từ:** <trang chính thức hoặc lệnh cài>
- **Các thành phần:** <từng phần được cài và nó làm gì>
- **Cài đặt:** <các bước theo thứ tự, mỗi lệnh kèm ý nghĩa của lệnh và từng tùy chọn>
- **Thiết lập:** <file cấu hình, giá trị cần đổi, nó làm gì và lý do đổi>
- **Kiểm tra:** <lệnh hoặc thao tác, kết quả mong đợi>
- **Cần mạng khi chạy:** <có hay không>
- **Gỡ bỏ:** <cách gỡ, dữ liệu còn lại nằm ở đâu>
```

## Công cụ có sẵn trên máy

Đã cài trước khi có file này nên không có ghi chép các bước cài. Phiên bản xem ngày 29/12/2026.

| Công cụ | Phiên bản | Dùng cho | Kiểm tra |
|---|---|---|---|
| Python | 3.13.3 | Ngôn ngữ chạy toàn bộ ứng dụng và các hook bảo vệ | `python --version` |
| uv | 0.11.22 | Tải thư viện Python, tạo môi trường riêng cho dự án, khóa phiên bản | `uv --version` |
| Docker Desktop | Docker 28.3.2 | Chạy SearXNG (công cụ tìm web) tách khỏi máy chính, giai đoạn 5 | `docker --version` |

## uv: chuyển bộ nhớ đệm sang ổ D (tùy chọn)

Bộ nhớ đệm là nơi uv giữ các gói đã tải, để lần sau cài lại không phải tải nữa. Mặc định nó nằm ở `%LOCALAPPDATA%\uv\cache` trên ổ C.

1. Chạy trong PowerShell:
   ```powershell
   [Environment]::SetEnvironmentVariable('UV_CACHE_DIR', 'D:\uv-cache', 'User')
   ```
   Lệnh này lưu lâu dài một biến môi trường cho tài khoản Windows đang dùng (`'User'`). uv đọc biến `UV_CACHE_DIR` để biết đặt bộ nhớ đệm ở đâu.
2. Đóng hẳn VS Code và terminal rồi mở lại, vì chương trình đang mở không thấy biến mới.

| Lệnh | Dùng để làm gì |
|---|---|
| `uv cache dir` | In ra nơi đang đặt bộ nhớ đệm. Đúng thì ra `D:\uv-cache` |
| `uv cache clean` (chưa thử) | Xóa toàn bộ bộ nhớ đệm để lấy lại dung lượng. uv tải lại gói khi cần |

## Khung dự án Python

- **Dùng cho:** toàn bộ dự án, việc 0.3
- **Phiên bản:** ruff 0.17.8, pytest 9.2.0, pydantic 2.14.4, sounddevice 0.5.6, numpy 2.6.0, ngày 02/01/2027
- **Cần có trước:** Python 3.13, uv
- **Cần mạng khi chạy:** không. Chỉ cần mạng khi cài thư viện.

### Các thành phần

| Thành phần | Dùng để làm gì | Đưa lên Git? |
|---|---|---|
| `pyproject.toml` | Hồ sơ của dự án: tên, phiên bản Python, thư viện cần dùng, cấu hình ruff và pytest | Có |
| `uv.lock` | Ghi phiên bản chính xác của mọi thư viện, để máy nào cài cũng giống nhau. uv tự tạo, không sửa tay | Có |
| `.venv/` | Môi trường Python riêng của dự án, chứa thư viện đã cài. Không ảnh hưởng Python chung của máy | Không |
| `src/assistant/` | Code của ứng dụng | Có |
| `src/assistant/__init__.py` | Cho Python biết thư mục này là một gói, để viết được `import assistant` | Có |
| `config/` | Cài đặt người dùng sửa tay được, tách khỏi code | Có |
| `config/settings.toml` | Cài đặt chung: tên người dùng để trợ lý chào, mức log, thư mục chứa log và micro | Có |
| `logs/` | Log của ứng dụng, tự tạo khi chạy. Đổi nơi lưu ở mục `[log]` trong `config/settings.toml` | Không |
| `tests/` | Các bài kiểm tra tự động | Có |
| `tests/__init__.py` | Để các file test trùng tên ở thư mục khác nhau không bị lẫn | Có |
| `tests/test_config_files.py` | Kiểm tra mọi file trong `config/` viết đúng cú pháp TOML | Có |
| `tests/test_import_rules.py` | Báo lỗi khi code import trái quy tắc trong `docs/PROJECT_STRUCTURE.md` | Có |
| pydantic | Kiểm tra giá trị trong `config/` có hợp lệ không. Cài bằng `uv add pydantic`, đi kèm ứng dụng | Ghi trong `pyproject.toml` |
| sounddevice | Thu âm từ micro và phát ra loa. Cài bằng `uv add sounddevice numpy`, đi kèm ứng dụng | Ghi trong `pyproject.toml` |
| numpy | Chứa âm thanh dưới dạng mảng số, `sounddevice` cần nó để trả về đoạn vừa thu. Đi kèm ứng dụng | Ghi trong `pyproject.toml` |
| ruff | Soát lỗi code và kiểm tra định dạng. Chỉ dùng khi phát triển | Ghi trong `pyproject.toml` |
| pytest | Chạy các bài kiểm tra trong `tests/`. Chỉ dùng khi phát triển | Ghi trong `pyproject.toml` |

### Cài trên máy mới (chưa thử)

Dùng khi kho đã có `pyproject.toml` và `uv.lock`, chạy ở thư mục gốc của dự án:

| Lệnh | Dùng để làm gì |
|---|---|
| `uv sync` | Tạo `.venv` và cài đúng các phiên bản ghi trong `uv.lock` |
| `uv run pytest` | Chạy thử các bài kiểm tra để chắc chắn đã cài đúng |

### Cách khung được tạo lần đầu

Chỉ làm một lần, chạy ở thư mục gốc của dự án.

**1. Tạo `pyproject.toml`**

```powershell
uv init --bare --package --name assistant --author-from none --vcs none
```

| Phần | Dùng để làm gì |
|---|---|
| `uv init` | Khởi tạo một dự án Python |
| `--bare` | Chỉ tạo `pyproject.toml`, không tạo thêm file mẫu |
| `--package` | Coi dự án là một gói cài được, để test gọi được `import assistant` |
| `--name assistant` | Tên gói, phải trùng với thư mục `src/assistant`. Đặt khác, ví dụ `assistant-ai`, thì bước 4 báo lỗi `Expected a Python module at: src\assistant_ai\__init__.py` |
| `--author-from none` | Không lấy tên và email từ Git ghi vào file |
| `--vcs none` | Không tạo kho Git mới, vì dự án đã có |

**2. Giới hạn phiên bản Python**, sửa trong `pyproject.toml`:

```toml
requires-python = ">=3.13,<3.14"
```

Chỉ cho chạy bằng Python 3.13, vì các thư viện đã chốt được kiểm tra với bản này.

**3. Tạo các file** `src/assistant/__init__.py`, `config/settings.toml`, `tests/__init__.py`, `tests/test_config_files.py`. Phải có `src/assistant/__init__.py` trước bước 4, vì uv cài chính dự án vào môi trường.

**4. Cài ruff và pytest**

```powershell
uv add --dev ruff pytest
```

| Phần | Dùng để làm gì |
|---|---|
| `uv add` | Tải thư viện, ghi vào `pyproject.toml` và `uv.lock`, rồi cài vào `.venv` |
| `--dev` | Đánh dấu chỉ dùng khi phát triển, không đi kèm ứng dụng giao cho người dùng |
| `ruff pytest` | Hai thư viện cần cài |

**5. Thêm cấu hình** vào cuối `pyproject.toml`:

| Phần | Dùng để làm gì |
|---|---|
| `[tool.ruff]` và các mục con | Quy định ruff soát những lỗi nào. Nội dung chép từ mục 7 của `CODE_STYLE.md` |
| `[tool.pytest.ini_options]` | Cài đặt cho pytest, nội dung bên dưới |

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
```

`testpaths` cho pytest biết chỉ tìm bài kiểm tra trong `tests/`, không quét `.claude/` và `prototype/`.

### Kiểm tra

`uv run` chạy một lệnh bằng môi trường `.venv` của dự án, không cần kích hoạt môi trường trước.

| Lệnh | Dùng để làm gì | Kết quả đúng |
|---|---|---|
| `uv run python --version` | Xem dự án dùng Python nào | `Python 3.13.x` |
| `uv run ruff check .` | Tìm lỗi code trong cả thư mục (dấu `.`) | Không báo lỗi |
| `uv run ruff format --check .` | Xem code đúng định dạng chưa. `--check` chỉ báo, không sửa file | Không báo file nào |
| `uv run pytest` | Chạy các bài kiểm tra | Tất cả đều đạt |

### Gỡ bỏ (chưa thử)

Xóa thư mục `.venv`. Code và cấu hình không bị ảnh hưởng, tạo lại bằng `uv sync`.

## Micro

- **Dùng cho:** `audio`, từ việc 0.5
- **Thiết lập trong Windows:** `Win + I` → System → Sound → Input → chọn micro, kéo **Input volume** lên khoảng 80-100. Để mức thấp thì tiếng thu được quá nhỏ.
- **Thiết lập trong ứng dụng:** `microphone` ở mục `[audio]` trong `config/settings.toml`. Để trống là dùng micro mặc định của Windows, hoặc ghi một phần tên micro.
- **Kiểm tra:** lệnh dưới thu 5 giây rồi phát lại, không lưu file. `select_microphone('')` là chọn micro mặc định, `abs(a).max()` là mức to nhất của đoạn vừa thu.
  ```powershell
  uv run python -c "from assistant.audio import *; m = select_microphone('', list_microphones()); print('Noi di:', m.name); a = record_audio(m, 5); print('Muc to nhat:', abs(a).max()); play_audio(a, SAMPLE_RATE_HZ)"
  ```
  Mức to nhất nên từ 0.1 tới 0.9. Gần 0 là không thu được tiếng, bằng 1.0 là bị rè. Đo ngày 02/01/2027: trước khi chỉnh 0.05, sau khi chỉnh 0.58 và nghe rõ.

## ActivityWatch

- **Dùng cho:** `habits`, giai đoạn 6. Cài sớm để có đủ 10 ngày dữ liệu.
- **Phiên bản:** 0.14.5, ngày 29/12/2026
- **Tải từ:** https://activitywatch.net
- **Các thành phần** (tự chạy cùng nhau khi mở ActivityWatch):
  - `aw-qt`: biểu tượng ở khay hệ thống, bật và tắt các phần còn lại.
  - `aw-server`: lưu dữ liệu và mở trang xem ở cổng 5600, chỉ truy cập được từ máy này.
  - `aw-watcher-window`: ghi ứng dụng nào đang được dùng.
  - `aw-watcher-afk`: ghi lúc nào có người dùng máy, lúc nào rời máy.
- **Cài đặt:** chạy bộ cài cho Windows, rồi mở ActivityWatch từ Start Menu.
- **Thiết lập:**
  1. Mở `%LOCALAPPDATA%\activitywatch\activitywatch\aw-watcher-window\aw-watcher-window.toml`. File này quy định `aw-watcher-window` được ghi những gì.
  2. Bỏ dấu `#` ở đầu dòng và sửa giá trị. Dòng còn dấu `#` thì không có hiệu lực:
     ```toml
     [aw-watcher-window]
     exclude_title = true
     exclude_apps = ["(?i)bitwarden", "(?i)keepass"]
     ```
     `exclude_title` không lưu tiêu đề cửa sổ, vì tiêu đề có thể lộ nội dung riêng tư mà dự án chỉ cần tên ứng dụng. `exclude_apps` không ghi gì về ứng dụng nhạy cảm, thay bằng tên ứng dụng đang dùng. `(?i)` nghĩa là không phân biệt chữ hoa, chữ thường.
  3. Thoát ActivityWatch ở khay hệ thống rồi mở lại, để nó đọc cấu hình mới.
  4. Muốn tự chạy cùng Windows (chưa thử): `Win + R`, gõ `shell:startup` để mở thư mục chứa những thứ tự chạy khi đăng nhập, rồi đặt shortcut của ActivityWatch vào đó.
- **Kiểm tra:** mở `http://localhost:5600`, thấy dữ liệu mới và tiêu đề cửa sổ hiện là `excluded`.
- **Cần mạng khi chạy:** không. Dữ liệu chỉ nằm trên máy.
- **Gỡ bỏ (chưa thử):** gỡ trong Settings → Apps. Dữ liệu và cấu hình nằm trong `%LOCALAPPDATA%\activitywatch`, muốn xóa hết thì xóa cả thư mục này.
