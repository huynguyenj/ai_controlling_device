# Cài đặt và thiết lập

Cách cài lại từ đầu mọi thư viện, công cụ, model và dịch vụ bên thứ ba mà dự án dùng. Đọc khi cài máy mới, và cập nhật mỗi khi cài thêm thứ gì.

Lý do chọn, giấy phép và cách gọi trong code nằm ở `docs/TECH_STACK.md`, không chép lại ở đây.

## Quy tắc ghi

- Ghi ngay khi cài xong và kiểm tra chạy được, commit cùng nhánh với việc cần tới nó.
- Chỉ ghi bước đã thật sự làm. Bước lấy từ tài liệu mà chưa thử thì ghi rõ "chưa thử".
- Nâng phiên bản hoặc đổi thiết lập thì sửa mục cũ, không thêm mục mới. Gỡ bỏ thì xóa mục đó.
- Thư viện Python đã nằm trong `uv.lock` và không cần thiết lập gì thêm thì không cần mục riêng, vì `uv sync` cài lại được.
- Không ghi mật khẩu, khóa hay token. Chỉ ghi tên biến và nơi lấy.

Mẫu cho mỗi mục:

```
## <Tên>
- **Dùng cho:** <chức năng nào cần, từ giai đoạn nào>
- **Phiên bản:** <bản đã kiểm tra>, ngày <ngày/tháng/năm>
- **Tải từ:** <trang chính thức hoặc lệnh cài>
- **Cài đặt:** <các bước theo thứ tự>
- **Thiết lập:** <file cấu hình, giá trị cần đổi và lý do>
- **Kiểm tra:** <lệnh hoặc thao tác, kết quả mong đợi>
- **Cần mạng khi chạy:** <có hay không>
- **Gỡ bỏ:** <cách gỡ, dữ liệu còn lại nằm ở đâu>
```

## Công cụ có sẵn trên máy

Đã cài trước khi có file này nên không có ghi chép các bước cài. Phiên bản xem ngày 29/12/2026.

| Công cụ | Phiên bản | Dùng cho | Kiểm tra |
|---|---|---|---|
| Python | 3.13.3 | Toàn bộ ứng dụng và hook | `python --version` |
| uv | 0.11.22 | Quản lý gói Python | `uv --version` |
| Docker Desktop | Docker 28.3.2 | Chạy SearXNG, giai đoạn 5 | `docker --version` |

## ActivityWatch

- **Dùng cho:** `habits`, giai đoạn 6. Cài sớm để có đủ 10 ngày dữ liệu.
- **Phiên bản:** 0.14.5, ngày 29/12/2026
- **Tải từ:** https://activitywatch.net
- **Cài đặt:** chạy bộ cài cho Windows, rồi mở ActivityWatch từ Start Menu.
- **Thiết lập:**
  1. Mở `%LOCALAPPDATA%\activitywatch\activitywatch\aw-watcher-window\aw-watcher-window.toml`.
  2. Bỏ dấu `#` ở đầu dòng và sửa giá trị. Dòng còn dấu `#` thì không có hiệu lực:
     ```toml
     [aw-watcher-window]
     exclude_title = true
     exclude_apps = ["(?i)bitwarden", "(?i)keepass"]
     ```
     `exclude_title` không lưu tiêu đề cửa sổ, vì tiêu đề có thể lộ nội dung riêng tư mà dự án chỉ cần tên ứng dụng. `exclude_apps` không ghi gì về ứng dụng nhạy cảm, thay bằng tên ứng dụng đang dùng.
  3. Thoát ActivityWatch ở khay hệ thống rồi mở lại.
  4. Muốn tự chạy cùng Windows (chưa thử): `Win + R`, gõ `shell:startup`, đặt shortcut của ActivityWatch vào đó.
- **Kiểm tra:** mở `http://localhost:5600`, thấy dữ liệu mới và tiêu đề cửa sổ hiện là `excluded`.
- **Cần mạng khi chạy:** không. Dữ liệu chỉ nằm trên máy.
- **Gỡ bỏ (chưa thử):** gỡ trong Settings → Apps. Dữ liệu và cấu hình nằm trong `%LOCALAPPDATA%\activitywatch`, muốn xóa hết thì xóa cả thư mục này.
