# Quy tắc vẽ sơ đồ

Áp dụng khi mô tả logic, cấu trúc code hoặc quy trình làm việc bằng sơ đồ. Đọc trước khi vẽ hoặc sửa sơ đồ.

Sơ đồ viết bằng **Mermaid** ngay trong file md: lưu được trong Git, so sánh được từng thay đổi, và GitHub hiển thị trực tiếp. Trong VS Code, nếu bản xem trước không hiện hình, cài extension "Markdown Preview Mermaid Support".

## Chọn loại sơ đồ

| Câu hỏi cần trả lời | Loại sơ đồ | Cú pháp Mermaid |
|---|---|---|
| Ai dùng hệ thống để làm gì? | Use case | `flowchart LR`, xem ghi chú dưới |
| Một việc diễn ra qua những bước và nhánh nào? | Activity | `flowchart TD` |
| Các thành phần gọi nhau theo thứ tự nào? | Sequence | `sequenceDiagram` |
| Đối tượng có những trạng thái nào, đổi khi nào? | State | `stateDiagram-v2` |
| Các lớp có dữ liệu gì, liên quan ra sao? | Class | `classDiagram` |
| Thư mục, chức năng phụ thuộc nhau thế nào? | Component | `flowchart` có `subgraph` |
| Quy trình làm việc của người và AI? | Workflow | `flowchart TD` |

Use case vẽ bằng `flowchart`: tác nhân là `["👤 Tên"]`, ca sử dụng là `(["Tên"])`, ranh giới hệ thống là `subgraph`.

## Khi nào phải vẽ

| Tình huống | Sơ đồ cần có |
|---|---|
| Thêm khả năng mới cho người dùng | Cập nhật use case |
| Logic có từ 4 nhánh trở lên hoặc có vòng lặp khó theo dõi | Activity |
| Từ 3 chức năng trở lên phối hợp, hoặc có gọi bất đồng bộ | Sequence |
| Có từ 3 trạng thái trở lên | State |
| Thêm chức năng hoặc đổi quan hệ phụ thuộc | Component |

Không vẽ cho hàm đơn giản. Sơ đồ chỉ lặp lại code từng dòng thì không có ích.

## Nơi lưu

- **Sơ đồ toàn hệ thống:** `docs/diagrams/system.md`.
- **Sơ đồ của riêng một chức năng:** `docs/diagrams/<chức năng>.md`, ví dụ `docs/diagrams/habits.md`.
- **Docstring** của logic phức tạp ghi đường dẫn tới sơ đồ, không chép sơ đồ vào code.

## Cách vẽ

- Chỉ vẽ phần đang làm hoặc đã có. Không vẽ trước cho giai đoạn chưa tới.
- Mỗi sơ đồ trả lời **một câu hỏi**. Ghi câu hỏi đó ngay phía trên.
- Tối đa khoảng 20 ô, hoặc 7 thành phần trong sequence. Nhiều hơn thì tách.
- Nhãn viết bằng tiếng Việt, ngắn. Tên chức năng, lớp, hàm giữ đúng như trong code.
- Hình khối có nghĩa cố định: `([ ])` là bắt đầu hoặc kết thúc, `[ ]` là bước làm, `{ }` là câu hỏi rẽ nhánh, `[( )]` là nơi lưu dữ liệu.
- Mọi nhánh từ `{ }` đều có nhãn, ví dụ `Có` và `Không`.
- Vẽ cả nhánh lỗi và nhánh bị từ chối, không chỉ trường hợp thành công.
- Đặt nhãn trong dấu `"..."` nếu có dấu ngoặc, dấu phẩy hoặc ký tự đặc biệt.
- Không dùng màu để mang ý nghĩa duy nhất, vì màu hiển thị khác nhau giữa nền sáng và nền tối.

## Giữ sơ đồ đúng với code

- Thay đổi luồng xử lý thì sửa sơ đồ **trong cùng nhánh** với code.
- Khi code và sơ đồ khác nhau, AI không tự đoán bên nào đúng. Nêu chỗ khác và hỏi chủ dự án.
- Sau khi sửa, mở bản xem trước để chắc sơ đồ vẫn hiển thị được.
