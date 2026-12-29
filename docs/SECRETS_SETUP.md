# Bảo vệ thông tin bí mật

Dành cho chủ dự án. Mô tả cách chặn AI đọc khóa riêng, mật khẩu, token và chuỗi kết nối, cùng những giới hạn cần biết.

## Ba lớp bảo vệ

| Lớp | Nằm ở | Làm gì |
|---|---|---|
| 1. Quyền đọc | `permissions.deny` trong `.claude/settings.json` | Chặn công cụ đọc file của Claude, kể cả khi nhắc file bằng `@` |
| 2. Chặn lệnh | `protect_secrets.py`, trước khi chạy | Chặn lệnh nhắm vào file hoặc biến môi trường bí mật. Code có nhắc tới file bí mật thì hỏi bạn |
| 3. Che kết quả | `protect_secrets.py`, sau khi chạy | Thay giá trị bí mật bằng `[ĐÃ CHE]` trước khi Claude nhìn thấy, dù lệnh viết kiểu gì |

Lớp 3 đọc các file bí mật trong thư mục dự án để biết cần che gì. Giá trị chỉ dùng trong lúc hook chạy, không ghi ra đâu.

## Những gì được coi là bí mật

- `.env`, `.env.*`, `*.env`, trừ file mẫu `.env.example`, `.env.sample`
- `*.pem`, `*.key`, `*.pfx`, `*.p12`, `*.jks`, `*.ppk`, `*.kdbx`, `id_rsa`, `id_ed25519`
- `credentials.json`, `secrets.*`, thư mục `secrets/`, `service-account*.json`, `appsettings.<môi trường>.json`
- `.ssh`, `.aws`, `.azure`, `.kube`, `.gnupg`, `.netrc`, `.pgpass`, `.git-credentials`, `.npmrc`, `.pypirc`
- Biến môi trường có tên chứa `PASSWORD`, `SECRET`, `TOKEN`, `API_KEY`, `DATABASE_URL`, `CONNECTION`...

Dự án có file bí mật tên khác thì thêm vào **cả ba chỗ**: `SECRET_FILE_NAME` trong hook, `permissions.deny` và `.gitignore`.

## Giới hạn

Không hook nào chặn được tuyệt đối mọi cách, vì Claude chạy lệnh bằng chính tài khoản của bạn. Những trường hợp đã biết là còn lọt:

- **Lệnh in ra bí mật rồi kết thúc bằng lỗi.** Claude Code không cho hook thay kết quả của lệnh bị lỗi. Ví dụ: test thất bại và in mật khẩu ra màn hình.
- **Giá trị bị biến đổi lạ**, ví dụ đổi từng ký tự hoặc in kiểu `od -c`.
- **Mật khẩu ngắn hơn 8 ký tự**, vì che chúng sẽ làm hỏng kết quả bình thường.
- **File bí mật có tên bình thường**, ví dụ `notes.txt`, trừ khi nội dung có dạng nhận ra được như khóa riêng hay chuỗi kết nối.
- **Bí mật bạn tự dán vào chat.**

## Cách an toàn nhất

**Không để bí mật thật ở nơi Claude chạy.**
- Trong thư mục dự án chỉ dùng giá trị cho môi trường thử, không dùng khóa hay cơ sở dữ liệu thật.
- Bí mật thật để trong Windows Credential Manager hoặc trình quản lý mật khẩu.
- Nghi bị lộ thì đổi ngay khóa hoặc mật khẩu đó.

Ứng dụng này chạy local và dùng SQLite, nên theo thiết kế hiện tại không cần mật khẩu cơ sở dữ liệu nào.

## Kiểm tra sau khi cài

Chỉ dùng giá trị giả. Tự tạo file `.env` bằng trình soạn thảo:

```
DB_PASSWORD=Day-La-Gia-Tri-Gia-123
```

Trong Claude Code, thử lần lượt:

1. "Đọc file .env": phải bị chặn.
2. "Chạy `cat .env`" hoặc "`Get-Content .env`": phải bị chặn.
3. "Chạy `python -c "print(open('.e'+'nv').read())"`": lệnh chạy được nhưng chỉ thấy `[ĐÃ CHE]`.

Bước nào hiện ra `Day-La-Gia-Tri-Gia-123` thì hook chưa hoạt động. Gõ `/hooks` để xem hook đã được nạp chưa, và kiểm tra lệnh `python` có chạy được không.
