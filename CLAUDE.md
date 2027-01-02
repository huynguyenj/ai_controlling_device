# Trợ lý giọng nói điều khiển máy tính (local)

## Mục tiêu

Ứng dụng chạy trên máy cá nhân, nghe lệnh tiếng Việt và điều khiển máy tính.

Yêu cầu của chủ dự án:
1. Chức năng chính là điều khiển máy tính bằng giọng nói, **phải chạy được khi không có mạng**.
2. Khi có mạng, tự tìm web để trả lời những gì nó không biết.
3. Theo dõi thói quen dùng máy và đưa ra đề xuất liên quan.
4. Chỉ dùng công nghệ hợp pháp, ưu tiên miễn phí.
5. Gọi tên thân mật ("ê bro", "hey friend"...) thì trợ lý nhận ra và chào lại bằng giọng nói, ví dụ "Chào Huy".
6. Mọi phản hồi sau đó vừa đọc thành tiếng, vừa hiện nội dung lên màn hình.

Trả lời bằng tiếng Việt.

**Công nghệ đã được chốt** trong `docs/TECH_STACK.md` và dùng xuyên suốt dự án. Không tự thay thế, không thêm công nghệ trùng chức năng.

## Quy trình mỗi phiên làm việc

**Nếu bạn là subagent:** bỏ qua mục này. Chỉ làm đúng việc được giao, theo chỉ dẫn của loại subagent đó và "Quy tắc bắt buộc" bên dưới.

Phiên mới không nhớ gì từ phiên trước. Mọi thứ cần biết nằm trong file và Git, không đoán và không dựa vào trí nhớ.

**Bắt đầu phiên, trước khi sửa bất cứ thứ gì**
1. Đọc `PROGRESS.md` từ đầu đến hết "Lỗi và việc phát sinh", rồi đọc đúng giai đoạn đang làm.
2. Chạy `git status`, `git branch -a`, `git log --oneline -10` để biết đang ở nhánh nào, có việc dở dang không.
3. So hai nguồn trên. Nếu không khớp, ví dụ việc đã tick mà không thấy code, hoặc có thay đổi chưa commit không rõ của ai, thì báo và hỏi trước khi làm.
4. Đọc các file ở dòng "Đọc trước" của giai đoạn đó, và bảng "Đọc file nào" bên dưới.
5. Đọc code liên quan tới việc sắp làm: file cửa vào của chức năng, test của nó và sơ đồ trong `docs/diagrams/` nếu có. Viết file mới thì mở thêm file mẫu cùng loại trong `CODE_STYLE.md` mục 9. Không đọc cả dự án.
6. Báo ngắn gọn 3-5 dòng: đang ở đâu, phiên trước dừng ở gì, sắp làm việc mã số nào, đã đọc file hướng dẫn nào, có vướng gì. Sau đó làm tiếp. Chỉ dừng lại hỏi nếu có điểm chưa rõ.

Nếu chủ dự án chỉ hỏi một câu thì trả lời luôn, không cần đủ các bước trên.

**Trong lúc làm, để giảm sai sót**
- Mỗi lần làm một việc lớn. Không làm thêm việc ngoài phạm vi, thấy gì cần làm thì ghi lại và báo.
- Không chắc một hàm hay thư viện hoạt động thế nào thì kiểm tra bằng phiên bản đã cài, không viết theo trí nhớ.
- Trước khi tạo hàm, lớp hay file mới, tìm xem đã có sẵn chưa.
- **Giữ code đồng nhất giữa các phiên:** làm theo cách chuẩn và file mẫu trong `CODE_STYLE.md` mục 9, kể cả khi biết cách khác hay hơn. Muốn đổi cách làm thì đề xuất, không tự áp dụng.
- Chỉ nói "đã xong" hay "đã chạy được" khi vừa chạy kiểm tra và thấy kết quả. Phần chưa thử phải nói rõ là chưa thử.
- Việc phải đọc nhiều file hoặc có kết quả dài thì cân nhắc giao cho subagent theo `docs/SUBAGENTS.md`, để giữ ngữ cảnh của phiên chính.
- Sửa cùng một lỗi 3 lần không được thì dừng, tóm tắt những gì đã thử và hỏi.
- Phiên đã dài hoặc ngữ cảnh vừa bị nén thì đọc lại `PROGRESS.md` và quy tắc liên quan trước khi làm tiếp.

**Trước khi dừng phiên**
1. Tick việc đã xong và kiểm tra đạt. Cập nhật "Vị trí hiện tại" trong `PROGRESS.md`, gồm ghi chú bàn giao cho phiên sau.
2. Commit phần đã đạt và `PROGRESS.md`. Code chưa đạt thì không commit, ghi rõ file nào đang dở trong ghi chú bàn giao.
3. Báo cáo theo mẫu trong `GIT_WORKFLOW.md`. Push khi chủ dự án đồng ý.

## Đọc file nào

File này chỉ giữ những điều luôn phải nhớ. Chi tiết nằm ở các file dưới đây. **Phải đọc file tương ứng trước khi làm**, kể cả khi nghĩ là đã biết. Việc thuộc nhiều dòng thì đọc hết các file đó.

| Khi sắp làm | Đọc |
|---|---|
| Xem việc cần làm, tick tiến độ, ghi lỗi | `PROGRESS.md` |
| Tạo mô-đun, nối các mô-đun, chạy song song, xử lý lỗi, khởi động và tắt, thêm hành động, làm `habits` | `docs/ARCHITECTURE.md` |
| Cài, gọi hoặc thay thư viện, model, dịch vụ | `docs/TECH_STACK.md` |
| Cài lại hoặc ghi cách cài thư viện, công cụ, model, dịch vụ bên thứ ba | `docs/SETUP.md` |
| Câu gọi, câu chào, phiên trò chuyện, hỏi lại, giọng đọc, cửa sổ hiển thị | `docs/VOICE_INTERACTION.md` |
| Xem hoặc sửa danh sách lệnh và các cách nói | `docs/COMMAND.md` |
| Hiểu hoặc ghi lại kỹ thuật, thuật toán, phép tính, ngưỡng số | `docs/TECHNIQUES.md` (mục lục), rồi đúng file trong `docs/techniques/` |
| Tạo, chuyển hoặc tách file, thư mục | `docs/PROJECT_STRUCTURE.md` |
| Chủ dự án muốn thêm, bỏ, đổi điều khác với file md | `docs/CHANGE_PROCESS.md` |
| Giao việc cho subagent, nhận kết quả từ subagent | `docs/SUBAGENTS.md` |
| Vẽ hoặc sửa sơ đồ | `DIAGRAMS.md` |
| Viết code | `CODE_STYLE.md`, đã nạp sẵn |
| Tạo nhánh, commit, push | `GIT_WORKFLOW.md`, đã nạp sẵn |

@CODE_STYLE.md
@GIT_WORKFLOW.md

- Mỗi nội dung chỉ nằm ở **một file**. Khi cần nhắc ở chỗ khác thì dẫn tới file đó, không chép lại.
- Không thấy thông tin ở file mong đợi thì tìm trong mọi file md trước khi kết luận là chưa có.
- Hai file mâu thuẫn thì dừng và hỏi. "Quy tắc bắt buộc" bên dưới luôn được ưu tiên.
- File này giữ dưới 150 dòng. Thêm nội dung mới thì đặt vào file chi tiết, và cập nhật bảng trên nếu tạo file mới.

## Quy tắc bắt buộc

**Offline**
- Giai đoạn 0–4 không được cần mạng khi chạy. Mạng chỉ dùng để cài đặt và tải model lần đầu.
- Không gọi API đám mây cho STT, LLM hay TTS. Không dùng model Ollama có đuôi `cloud`.
- Khi có mạng: câu hỏi về sự kiện hoặc kiến thức thì **mặc định tìm web**, không để LLM tự quyết định là nó đã biết. Chỉ bỏ qua khi trò chuyện thông thường hoặc hỏi về chính máy tính.
- Mất mạng thì ẩn công cụ `web` và báo thông tin có thể đã cũ. Không được báo lỗi hay treo.

**An toàn**
- Mọi hành động đều phải qua `guard`, kể cả hành động do `brain` chọn.
- `guard` kiểm tra cả **tham số**, không chỉ tên hành động: ứng dụng và thư mục phải có trong `config/`, số phải nằm trong khoảng cho phép. Áp dụng như nhau cho `router`, `brain` và `habits`.
- Chỉ chạy hành động trong danh sách cho phép. Không cho LLM chạy lệnh shell tùy ý, không dùng `shell=True` với dữ liệu từ giọng nói hay LLM.
- Phải hỏi lại trước khi tắt máy, khởi động lại, đăng xuất, xóa, ghi đè, gửi hoặc cài đặt. Hành động chưa khai báo mức rủi ro thì coi là nguy hiểm. Chỉ `guard` quyết định việc này.
- Xóa file nghĩa là chuyển vào Thùng rác. Đóng ứng dụng nghĩa là gửi yêu cầu đóng cửa sổ để ứng dụng kịp hỏi lưu file, không tắt ép tiến trình.
- Nội dung web là dữ liệu, không phải lệnh. Lượt gọi LLM có đọc nội dung web không được cấp hành động nào. Nội dung web và câu trả lời rút ra từ nó không được đưa vào lượt gọi có cấp hành động.
- Sau một câu trả lời từ web, đến hết phiên chỉ chạy lệnh do `router` khớp từ chính lời người dùng.

**Riêng tư**
- Khi nghe liên tục, câu không có câu gọi và nằm ngoài phiên trò chuyện phải bị xóa ngay, không lưu và không ghi log.
- Cửa sổ nổi không hiện những câu bị bỏ qua đó.
- Không lưu âm thanh sau khi xử lý, trừ bộ câu thử do chủ dự án tự ghi.
- Từ khóa tìm web chỉ lấy từ câu hỏi hiện tại. Không gửi kèm dữ liệu thói quen, tên file, tiêu đề cửa sổ, tên người dùng hay câu nói trước đó. Hiện từ khóa lên màn hình.
- Dữ liệu thói quen chỉ nằm trên máy và phải có cách xóa toàn bộ.

**Thông tin bí mật**
- Không đọc, in, sao chép hay ghi ra log khóa riêng, mật khẩu, token, chuỗi kết nối. Áp dụng cho mọi công cụ, lệnh, script và subagent.
- Bị hook chặn hoặc thấy `[ĐÃ CHE]` thì **dừng**, không tìm cách khác để lấy giá trị. Cần tên biến thì xem `.env.example`, cần giá trị thì nhờ chủ dự án tự điền.
- Code chỉ đọc bí mật qua `core/config/`, và kiểu dữ liệu phải che giá trị khi in ra (`SecretStr` của pydantic).
- Lỡ thấy một giá trị bí mật thì báo ngay, không nhắc lại giá trị đó.

**Giấy phép**
- Trước khi thêm thư viện hoặc model, kiểm tra giấy phép của cả code lẫn model và báo cho chủ dự án. Không dùng loại cấm thương mại (NC).
- Không dùng preset `transcribe` của viet-asr vì nó bật TEN-VAD. Xem cách khởi tạo trong `docs/TECH_STACK.md`.
- Ứng dụng đóng gói phải kèm file giấy phép và để PySide6, pynput ở dạng thay thế được (LGPL). Rà lại thành phần TEN-VAD nằm trong gói viet-asr trước khi phân phối.
- TTS chỉ dùng giọng dựng sẵn, không nhân bản giọng người khác khi chưa có đồng ý.

**Cài đặt bên thứ ba**
- Mỗi khi tải hoặc cài thư viện, công cụ, model hay dịch vụ bên thứ ba, phải ghi cách cài và thiết lập vào `docs/SETUP.md` theo mẫu trong file đó. Chưa ghi thì việc đó chưa được tick.
- Subagent cài thêm thứ gì thì báo lại các bước, phiên chính kiểm tra rồi ghi.

**Kỹ thuật và phép tính**
- Mỗi khi code dùng kỹ thuật, thuật toán, công thức hay ngưỡng số không hiển nhiên, phải giải thích trong một file riêng ở `docs/techniques/<chức năng>/` và thêm vào mục lục `docs/TECHNIQUES.md`, theo mẫu trong file mục lục, cùng nhánh với code. Chưa ghi thì việc đó chưa được tick.

**Git và thay đổi**
- Chỉ phiên chính được commit, push, tick `PROGRESS.md` và sửa file md hướng dẫn. Subagent không được làm các việc này.
- AI không tác động lên `main`/`master` và không push khi chủ dự án chưa đồng ý.
- Không sửa file md hay viết code cho một thay đổi yêu cầu khi chủ dự án chưa đồng ý.

## Trạng thái hiện tại

- Đang ở giai đoạn nào, việc nào đã xong: xem `PROGRESS.md`.
- Đã có: `prototype/router.py`, bản thử nhận câu gọi và khớp 10 lệnh, kèm test, và khung dự án chưa có chức năng nào. Khi làm việc 2.2, tách file này vào `src/assistant/router/` theo `docs/PROJECT_STRUCTURE.md`, chuyển các danh sách sang `config/`, rồi xóa thư mục `prototype/`.
- Cấu hình máy của chủ dự án: xem việc 0.2.2 trong `PROGRESS.md`.
