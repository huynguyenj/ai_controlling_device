# Tiến độ dự án

Danh sách việc theo từng giai đoạn. Nguồn duy nhất cho biết việc nào đã xong, việc nào chưa, và điều kiện để sang giai đoạn sau. Chỉ sang giai đoạn sau khi đạt điều kiện. Không tự làm trước giai đoạn sau nếu chưa được yêu cầu.

## Vị trí hiện tại

- **Giai đoạn:** 1
- **Việc lớn đang làm:** 1.1, chưa bắt đầu
- **Việc tiếp theo:** 1.1.1
- **Đang vướng:** không
- **Bàn giao cho phiên sau:**
  - 0.2.3 còn chờ chủ dự án quyết định trong `docs/COMMAND.md`: lệnh 7b "mở tệp" (mới, ngoài 10 lệnh) và câu "cho máy ngủ" ở lệnh 9.
  - 0.2.4 đã chốt câu gọi, câu chào mặc định trong `docs/VOICE_INTERACTION.md`, tên gọi là Huy.

AI cập nhật mục này mỗi khi xong một việc lớn hoặc khi dừng giữa chừng. "Bàn giao" tối đa 3 dòng: nhánh đang làm, file đang dở, điều phiên sau cần biết. Ghi đè nội dung cũ, không cộng dồn.

## Quy tắc cho AI

**Đọc tiết kiệm**
- Đầu phiên chỉ đọc từ đầu file đến hết "Lỗi và việc phát sinh", rồi đọc đúng giai đoạn hiện tại. Không đọc các giai đoạn khác khi chưa cần.
- Việc đã `[x]` thì **không làm lại và không đọc lại code để kiểm tra**, trừ khi test lỗi, có thay đổi liên quan, hoặc chủ dự án yêu cầu.

**Trước khi bắt đầu một việc lớn**
- Dấu tick nằm trong nhánh chức năng nên chưa có trên nhánh chính nếu chưa được merge. Chạy `git branch -a` để xem việc đó đã có nhánh chưa. Nếu có, xem `git show <nhánh>:PROGRESS.md` và tiếp tục trên nhánh đó, không làm lại từ đầu.
- Việc này cần code của một nhánh chưa merge thì hỏi chủ dự án.

**Khi nào được tick**
- Chỉ tick khi việc đã làm xong **và** đã kiểm tra đạt. Viết xong code mà chưa chạy thử thì chưa được tick.
- Tick ngay khi xong từng việc nhỏ, commit cùng với code của việc đó.
- Việc lớn chỉ được tick khi mọi việc nhỏ bên trong đã tick. Khi đó đề xuất file mẫu cho `CODE_STYLE.md` mục 9 nếu có loại file mới.
- Việc có dấu 👤 do chủ dự án làm. Chỉ tick khi chủ dự án nói đã xong.
- "Điều kiện đạt" chỉ tick khi có số đo thật và chủ dự án xác nhận. Ghi số đo ngay bên cạnh.

**Cách ghi**
- Đổi `[ ]` thành `[x]`, không đổi mã số và không xóa việc đã xong (trừ lỗi cũ, xem "Khi sửa lỗi").
- Việc làm dở thì để `[ ]` và thêm ghi chú ngắn: `— còn thiếu: ...`.
- Việc không làm nữa thì gạch ngang và ghi lý do: `- [x] ~~2.4.3 ...~~ — bỏ: lý do`.
- Ghi chú tối đa một dòng. Chi tiết để trong commit.

**Khi kế hoạch thay đổi**

File này thay đổi theo quá trình phát triển. Danh sách việc là kế hoạch hiện tại, không phải cố định.

| Tình huống | AI làm gì | Có phải hỏi trước? |
|---|---|---|
| Thêm chức năng mới | Thêm việc lớn kèm việc nhỏ và tên nhánh vào giai đoạn phù hợp | Có, theo `docs/CHANGE_PROCESS.md` |
| Đổi cách hoạt động của chức năng đã xong | Thêm việc nhỏ mới trong việc lớn đó, bỏ tick việc lớn, ghi lý do | Có, như trên |
| Bỏ một chức năng | Gạch ngang, ghi lý do, không xóa dòng | Có, như trên |
| Đổi thứ tự làm | Giữ nguyên mã số, chỉ đổi "Việc tiếp theo" và ghi lý do | Có |
| Phát hiện lỗi | Thêm vào "Lỗi và việc phát sinh" | Không, nhưng phải báo |
| Chia nhỏ một việc đang làm cho dễ hơn, không đổi kết quả | Thêm việc nhỏ | Không, nhưng phải báo |

- Mã số mới lấy số tiếp theo trong nhóm, không đánh số lại việc cũ. Giai đoạn mới lấy số 8 trở đi, dù được làm sớm hơn.
- Chỉ sửa phần bị ảnh hưởng, không viết lại cả file.
- Thay đổi làm "Điều kiện đạt" của một giai đoạn không còn đúng thì sửa luôn điều kiện đó.

**Khi sửa lỗi**
- Mỗi lỗi một dòng: mã `L1`, `L2`..., mô tả, việc liên quan, nhánh `fix/...`.
- Lỗi chặn việc đang làm hoặc ảnh hưởng an toàn, riêng tư thì đề xuất sửa ngay. Lỗi khác thì hỏi chủ dự án muốn sửa lúc nào.
- Không bỏ tick việc cũ chỉ vì có một lỗi nhỏ. Bỏ tick khi chức năng đó thật sự không dùng được.
- Tick khi đã có test tái hiện lỗi và test đó đạt. Lỗi không viết test được thì chủ dự án xác nhận.
- Có hơn 15 lỗi đã tick thì xóa bớt những dòng cũ nhất. Lịch sử vẫn còn trong Git.

Tên nhánh ghi cạnh mỗi việc lớn là nhánh dùng cho việc đó.

---

## Lỗi và việc phát sinh

Mẫu: `- [ ] L1 Mô tả lỗi (liên quan 2.4.1) — fix/actions-open-wrong-app`

- [ ] L1 Hai test `test_unreadable_input_blocks_the_call` của hook lỗi bảng mã trên Windows, hook vẫn chạy đúng (liên quan 0.1.3, 0.1.4) — 👤 thêm `encoding="utf-8"` vào `run_hook`

---

## Giai đoạn 0: Chuẩn bị

**Đọc trước:** `docs/PROJECT_STRUCTURE.md`, `docs/TECH_STACK.md`

- [x] **0.1 Tạo kho Git** 👤
  - [x] 0.1.1 👤 Đặt bộ file hướng dẫn vào thư mục gốc
  - [x] 0.1.2 👤 Tạo commit đầu tiên trên `master` và đẩy lên remote, theo `docs/GIT_SETUP.md`
  - [x] 0.1.3 👤 Kiểm tra hook chặn được `git commit --dry-run` khi đang ở `master`
  - [x] 0.1.4 👤 Kiểm tra hook chặn đọc file bí mật bằng `.env` giả, theo `docs/SECRETS_SETUP.md`
- [x] **0.2 Chốt thông tin đầu vào** 👤
  - [x] 0.2.1 👤 Cài Python 3.13
  - [x] 0.2.2 👤 Cung cấp cấu hình máy: phiên bản Windows, CPU, RAM, GPU và VRAM — Windows 11 Home 64-bit, i7-12700H, 16 GB, RTX 3050 Laptop 4 GB
  - [x] 0.2.3 👤 Chốt 10 lệnh, mỗi lệnh 3 cách nói — tạm chốt trong `docs/COMMAND.md`, vài lệnh mới có 1-2 cách nói
  - [x] 0.2.4 👤 Chốt danh sách câu gọi và câu chào
  - [x] 0.2.5 👤 Cài ActivityWatch, loại trừ ứng dụng nhạy cảm — bản 0.14.5, không lưu tiêu đề cửa sổ
- [x] **0.3 Dựng khung dự án** — `chore/project-setup-skeleton`
  - [x] 0.3.1 Tạo `pyproject.toml` và `uv.lock`, giới hạn Python `>=3.13,<3.14`
  - [x] 0.3.2 Cấu hình ruff và pytest theo `CODE_STYLE.md`
  - [x] 0.3.3 Tạo `src/assistant`, `config`, `tests` ở mức tối thiểu, có một test chạy được
  - [x] 0.3.4 Test tự động kiểm tra quy tắc import trong `docs/PROJECT_STRUCTURE.md`
- [x] **0.4 Phần dùng chung** — `feature/core-config-logging`
  - [x] 0.4.1 Đọc file cấu hình TOML và báo lỗi dễ hiểu khi sai
  - [x] 0.4.2 Thiết lập log, các lớp lỗi của dự án
- [x] **0.5 Thu âm thử** — `feature/audio-microphone-recording`
  - [x] 0.5.1 Chọn micro, thu âm 16 kHz mono
  - [x] 0.5.2 Phát lại đoạn vừa thu
- [x] **Điều kiện đạt:** micro ghi rõ, đủ 10 lệnh — mức to nhất 0.58, 10 lệnh trong `docs/COMMAND.md`, xác nhận ngày 02/01/2027

## Giai đoạn 1: Thử giọng nói

**Đọc trước:** `docs/PROJECT_STRUCTURE.md`, `docs/TECH_STACK.md`, `docs/VOICE_INTERACTION.md`

- [ ] **1.1 Chuyển giọng nói thành chữ** — `feature/stt-viet-asr-engine`
  - [ ] 1.1.1 Khởi tạo viet-asr không dùng TEN-VAD, chạy khi tắt mạng
  - [ ] 1.1.2 Làm sạch kết quả: bỏ câu rỗng, chuẩn hóa chữ
- [ ] **1.2 Bộ câu thử** — `test/stt-voice-samples`
  - [ ] 1.2.1 Công cụ thu từng câu kèm nội dung đúng, lưu vào `tests/voice/`
  - [ ] 1.2.2 👤 Ghi 100 câu: 60 câu lệnh, 20 câu lẫn tiếng Anh, 20 câu trong phòng ồn
  - [ ] 1.2.3 👤 Ghi 20 lần cho mỗi câu gọi
- [ ] **1.3 Chấm điểm** — `test/stt-accuracy-report`
  - [ ] 1.3.1 Công cụ chạy toàn bộ câu thử và tính tỷ lệ hiểu đúng
  - [ ] 1.3.2 Lập danh sách cách viết nghe được của câu gọi, tên ứng dụng, đưa vào `config/`
  - [ ] 1.3.3 Nếu dưới 90%: thử PhoWhisper, đưa số so sánh để chủ dự án quyết định
- [ ] **Điều kiện đạt:** hiểu đúng ít nhất 90% câu lệnh, chốt được câu gọi dùng được

## Giai đoạn 2: Điều khiển máy bằng giữ phím

**Đọc trước:** `docs/ARCHITECTURE.md`, `docs/PROJECT_STRUCTURE.md`, `docs/TECH_STACK.md`, `docs/VOICE_INTERACTION.md`

- [ ] **2.1 Kiểu dữ liệu chung** — `feature/core-action-models`
  - [ ] 2.1.1 Định nghĩa hành động: tên, tham số, mô tả, mức rủi ro
  - [ ] 2.1.2 `Command`, `ActionResult`, phản hồi gồm phần đọc và phần hiện
- [ ] **2.2 Khớp lệnh quen** — `feature/router-command-matching`
  - [ ] 2.2.1 Khớp đủ 10 lệnh với các cách nói đã chốt, mẫu câu nằm trong `config/`
  - [ ] 2.2.2 Sửa tên ứng dụng bị nghe lệch
  - [ ] 2.2.3 Xóa `prototype/` nếu còn, sau khi đã chuyển test sang
- [ ] **2.3 Kiểm tra an toàn** — `feature/guard-action-check`
  - [ ] 2.3.1 Chặn hành động ngoài danh sách và tham số không có trong `config/`
  - [ ] 2.3.2 Quyết định hành động nào phải hỏi lại, hết hạn sau 10 giây
  - [ ] 2.3.3 Ghi nhật ký hành động
- [ ] **2.4 Hành động với ứng dụng** — `feature/actions-app-control`
  - [ ] 2.4.1 Mở ứng dụng
  - [ ] 2.4.2 Đóng ứng dụng bằng yêu cầu đóng cửa sổ
  - [ ] 2.4.3 Chuyển cửa sổ
- [ ] **2.5 Hành động với âm thanh** — `feature/actions-media-control`
  - [ ] 2.5.1 Đặt âm lượng, tắt và bật tiếng
  - [ ] 2.5.2 Dừng và phát nhạc
- [ ] **2.6 Hành động hệ thống** — `feature/actions-system-control`
  - [ ] 2.6.1 Mở thư mục, chụp màn hình
  - [ ] 2.6.2 Khóa máy, tắt máy sau 30 giây và hủy được
- [ ] **2.7 Giữ phím để nói** — `feature/audio-push-to-talk`
  - [ ] 2.7.1 Giữ phím thì thu, thả phím thì xử lý
- [ ] **2.8 Giao diện tối thiểu** — `feature/ui-overlay-window`
  - [ ] 2.8.1 Cửa sổ nổi hiện câu nghe được và kết quả, không cướp con trỏ
  - [ ] 2.8.2 Hộp hỏi lại có nút đồng ý và hủy
- [ ] **2.9 Nối thành luồng hoàn chỉnh** — `feature/core-command-pipeline`
  - [ ] 2.9.1 Nối thu âm, nhận chữ, khớp lệnh, kiểm tra, thực hiện, hiện kết quả
  - [ ] 2.9.2 Câu không khớp thì báo "Tôi chưa hiểu lệnh này"
  - [ ] 2.9.3 Đo thời gian từng bước
  - [ ] 2.9.4 Chia luồng, khởi động và tắt theo `docs/ARCHITECTURE.md`, giao diện không bị đơ khi đang xử lý
  - [ ] 2.9.5 Một phần bị lỗi thì phần khác vẫn chạy, `guard` lỗi thì từ chối
- [ ] **Điều kiện đạt:** 👤 tắt mạng, thử 50 lần, đúng ít nhất 45, phản hồi dưới 1,5 giây

## Giai đoạn 3: Gọi tên và trả lời bằng giọng nói

**Đọc trước:** `docs/VOICE_INTERACTION.md`, `docs/ARCHITECTURE.md`, `docs/PROJECT_STRUCTURE.md`, `docs/TECH_STACK.md`

- [ ] **3.1 Nghe liên tục** — `feature/audio-voice-detection`
  - [ ] 3.1.1 Phát hiện tiếng nói, cắt thành từng câu
  - [ ] 3.1.2 Xóa ngay câu không gọi trợ lý, không ghi log
- [ ] **3.2 Nhận câu gọi** — `feature/router-wake-phrase`
  - [ ] 3.2.1 Nhận câu gọi ở đầu câu theo danh sách trong `config/`
  - [ ] 3.2.2 Phân biệt chỉ gọi tên và gọi kèm lệnh
- [ ] **3.3 Giọng đọc** — `feature/tts-vieneu-engine`
  - [ ] 3.3.1 Đọc câu trả lời bằng VieNeu-TTS khi tắt mạng
  - [ ] 3.3.2 Tạo sẵn âm thanh cho câu chào và câu cố định
  - [ ] 3.3.3 Ngừng nghe trong lúc đọc, tắt được tiếng đọc
- [ ] **3.4 Phiên trò chuyện** — `feature/router-conversation-session`
  - [ ] 3.4.1 Chào lại khi được gọi tên, không lặp câu vừa dùng
  - [ ] 3.4.2 Nghe tiếp 8 giây, tối đa 2 phút, kết thúc khi nói "thôi"
  - [ ] 3.4.3 Câu không hiểu thì bỏ qua, không gia hạn phiên
- [ ] **3.5 Xác nhận bằng giọng nói** — `feature/guard-voice-confirm`
  - [ ] 3.5.1 Chỉ nhận câu đồng ý trong danh sách cố định, còn lại là hủy
- [ ] **3.6 Vừa đọc vừa hiện** — `feature/ui-response-view`
  - [ ] 3.6.1 Hiện chữ ngay, không đợi đọc xong; lỗi giọng đọc thì chữ vẫn hiện
  - [ ] 3.6.2 Hiện trạng thái đang nghe hay không
- [ ] **Điều kiện đạt:** 👤 nhận đúng 18/20 lần gọi, chào trong 1,5 giây, kích hoạt nhầm tối đa 1 lần mỗi ngày

## Giai đoạn 4: Hiểu câu tự do

**Đọc trước:** `docs/ARCHITECTURE.md`, `docs/TECH_STACK.md`, `docs/PROJECT_STRUCTURE.md`

- [ ] **4.1 Kết nối LLM** — `feature/brain-ollama-client`
  - [ ] 4.1.1 👤 Cài Ollama và tải model theo cấu hình máy
  - [ ] 4.1.2 Gọi Ollama, xử lý khi nó không chạy hoặc quá lâu
- [ ] **4.2 LLM chọn hành động** — `feature/brain-choose-action`
  - [ ] 4.2.1 Tạo mô tả cho LLM từ định nghĩa hành động chung
  - [ ] 4.2.2 Đọc và kiểm tra lựa chọn của LLM, sai thì từ chối
  - [ ] 4.2.3 Nối vào luồng chính, chỉ dùng khi không khớp lệnh quen
- [ ] **4.3 Bộ câu mẫu** — `test/brain-sample-commands`
  - [ ] 4.3.1 Viết 50 câu kèm đáp án, có 10 câu phải từ chối hoặc hỏi lại
  - [ ] 4.3.2 Công cụ chấm điểm
- [ ] **Điều kiện đạt:** chọn đúng ít nhất 45/50 câu mẫu

## Giai đoạn 5: Tìm web

**Đọc trước:** `docs/ARCHITECTURE.md`, `docs/TECH_STACK.md`, `docs/VOICE_INTERACTION.md`, `docs/PROJECT_STRUCTURE.md`

- [ ] **5.1 Công cụ tìm kiếm** — `feature/web-searxng-client`
  - [ ] 5.1.1 👤 Cài Docker Desktop
  - [ ] 5.1.2 Cấu hình SearXNG chỉ mở trên máy, bật JSON
  - [ ] 5.1.3 Kiểm tra mạng, tìm kiếm và lấy kết quả
- [ ] **5.2 Đọc và trả lời** — `feature/web-answer-with-sources`
  - [ ] 5.2.1 Tải trang, lọc nội dung chính
  - [ ] 5.2.2 Trả lời kèm nguồn: đọc tóm tắt, màn hình hiện đầy đủ
  - [ ] 5.2.3 Quy định khi nào tìm web, khi mất mạng thì báo có thể đã cũ
- [ ] **5.3 An toàn khi dùng web** — `feature/web-content-isolation`
  - [ ] 5.3.1 Lượt gọi LLM đọc nội dung web không được cấp hành động
  - [ ] 5.3.2 Từ khóa tìm không chứa dữ liệu riêng tư, hiện lên màn hình
  - [ ] 5.3.3 Test với trang có câu lệnh gài bẫy
- [ ] **Điều kiện đạt:** 20 câu hỏi đều tìm web khi cần và có nguồn kiểm tra được

## Giai đoạn 6: Đề xuất theo thói quen

**Đọc trước:** `docs/ARCHITECTURE.md`, `docs/TECH_STACK.md`, `docs/VOICE_INTERACTION.md`, `docs/PROJECT_STRUCTURE.md`

- [ ] **6.1 Thu thập và lưu** — `feature/habits-activity-storage`
  - [ ] 6.1.1 Đọc lịch sử từ ActivityWatch
  - [ ] 6.1.2 Lưu SQLite, xóa được toàn bộ
- [ ] **6.2 Tìm thói quen** — `feature/habits-find-patterns`
  - [ ] 6.2.1 Gom theo ứng dụng, thứ và khung 30 phút
  - [ ] 6.2.2 Tính độ lặp lại, áp dụng ngưỡng 10 ngày và 70%
- [ ] **6.3 Đưa ra đề xuất** — `feature/habits-suggest-actions`
  - [ ] 6.3.1 Hỏi đúng khung giờ, tối đa 2 đề xuất mỗi ngày
  - [ ] 6.3.2 Từ chối 2 lần thì ẩn 30 ngày
  - [ ] 6.3.3 Được đồng ý thì gửi qua `guard`
- [ ] **Điều kiện đạt:** 👤 ít nhất một nửa đề xuất được chấp nhận

## Giai đoạn 7: Hoàn thiện

**Đọc trước:** `docs/TECH_STACK.md`, `docs/VOICE_INTERACTION.md`, `docs/PROJECT_STRUCTURE.md`

- [ ] **7.1 Khay hệ thống** — `feature/ui-tray-menu`
  - [ ] 7.1.1 Tạm dừng nghe, xem nhật ký, thoát
  - [ ] 7.1.2 Nút xóa dữ liệu thói quen
- [ ] **7.2 Chạy ổn định** — `feature/project-auto-start`
  - [ ] 7.2.1 Tự khởi động cùng Windows, bật tắt được
  - [ ] 7.2.2 Tự chạy lại khi gặp lỗi
- [ ] **7.3 Đóng gói** — `chore/project-build-installer`
  - [ ] 7.3.1 Đóng gói bằng PyInstaller
  - [ ] 7.3.2 Rà giấy phép, kèm file giấy phép, kiểm tra TEN-VAD trong viet-asr
  - [ ] 7.3.3 👤 Cài thử trên máy khác đã tắt mạng
- [ ] **Điều kiện đạt:** 👤 dùng 7 ngày liền không phải sửa
