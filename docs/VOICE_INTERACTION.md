# Gọi tên, chào và phản hồi

Cách trợ lý nghe, được gọi, hỏi lại và trả lời. Đọc trước khi làm câu gọi, phiên trò chuyện, xác nhận hành động, giọng đọc hoặc cửa sổ hiển thị.

## Câu gọi

- Mặc định: "ê bro", "hey friend", "trợ lý ơi". Danh sách nằm trong `config/`, chủ dự án tự thêm bớt được.
- Câu gọi phải nằm ở **đầu câu** và có từ hai từ trở lên. Không nhận riêng "bro" hay "friend", vì rất dễ kích hoạt nhầm.
- viet-asr là model tiếng Việt, nên có thể viết "bro", "hey friend" thành chữ khác. Mỗi câu gọi có danh sách **cách viết nghe được**, lấy từ kết quả STT thật trên giọng chủ dự án. Không tự đoán danh sách này.
- So khớp chính xác với danh sách đó trước. Chỉ dùng so khớp gần đúng nếu đã đo và không làm tăng kích hoạt nhầm.

## Hai cách gọi

| Người dùng nói | Trợ lý làm |
|---|---|
| Chỉ câu gọi: "Ê bro" | Chào lại, rồi nghe lệnh tiếp theo |
| Câu gọi kèm lệnh: "Ê bro, mở Chrome" | Làm luôn, không chào, rồi báo kết quả |

## Câu chào

- Chọn ngẫu nhiên, không lặp lại câu vừa dùng. Ví dụ: "Chào Huy, tôi nghe đây", "Có tôi đây Huy", "Huy cần gì nào?".
- Tên người dùng và các câu chào nằm trong `config/`. Âm thanh tạo sẵn, tạo lại khi cấu hình đổi. Không gọi LLM.

## Phiên trò chuyện

- Sau câu chào và sau mỗi câu trả lời, trợ lý nghe tiếp 8 giây mà không cần gọi lại. Thời gian tính từ lúc đọc xong, chỉnh được trong `config/`.
- Chỉ câu được hiểu thành lệnh hoặc câu hỏi mới gia hạn phiên. Câu không hiểu thì bỏ qua, không trả lời, không lưu, không gia hạn. Nhờ vậy tiếng TV hay người khác nói chuyện không giữ phiên mở mãi.
- Một phiên dài tối đa 2 phút, sau đó phải gọi lại.
- Phiên kết thúc khi hết giờ, hoặc khi người dùng nói "thôi", "cảm ơn".
- Màn hình phải cho thấy rõ trợ lý đang nghe hay không.

## Giữ phím để nói

- Giữ phím được tính là đã gọi trợ lý, nên không cần câu gọi.

## Hỏi lại trước hành động nguy hiểm

- Câu hỏi nêu rõ hành động và đối tượng: "Bạn muốn tắt máy phải không?".
- Chỉ chấp nhận câu trả lời trong danh sách cố định, ví dụ "đồng ý", "xác nhận", hoặc bấm nút trên màn hình. "Ừ", "ờ" không tính, vì dễ nghe nhầm. Không dùng LLM để hiểu câu trả lời.
- Một lần đồng ý chỉ dùng cho đúng hành động đang hỏi và hết hạn sau 10 giây.
- Im lặng, nghe không rõ hay trả lời khác đều là **hủy**.

## Phản hồi bằng giọng nói và màn hình

- Mỗi phản hồi gồm hai phần: `spoken_text` để đọc và `display_text` để hiện. Cả hai phải cùng nội dung, không mâu thuẫn.
- Câu ngắn thì hai phần giống nhau. Nội dung dài, danh sách, bảng hay đường dẫn thì đọc tóm tắt 1-2 câu, màn hình hiện đầy đủ kèm nguồn.
- Hiện chữ ngay khi có, không đợi đọc xong. TTS lỗi thì chữ vẫn phải hiện.
- Cửa sổ nổi không cướp con trỏ hay bàn phím của ứng dụng đang dùng. Nó tự ẩn khi hết phiên, trừ khi người dùng ghim lại.
- Người dùng tắt được tiếng đọc mà vẫn giữ phần chữ.
