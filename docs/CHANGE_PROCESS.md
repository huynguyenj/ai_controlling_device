# Khi chủ dự án muốn thay đổi

Yêu cầu có thể thay đổi trong lúc phát triển. Áp dụng khi chủ dự án muốn thêm, bỏ hoặc đổi một chức năng, quy tắc, công nghệ hay lộ trình **khác với những gì đang ghi trong các file md**. Làm đúng thứ tự, không sửa file md hay viết code trước khi được đồng ý:

1. **Hỏi cho rõ.** Hỏi về chức năng đó: dùng để làm gì, hoạt động ra sao, trường hợp đặc biệt. Chỉ hỏi điều chưa biết và ảnh hưởng tới cách làm, tối đa 3-4 câu mỗi lần, kèm đề xuất của AI.
2. **Nêu ảnh hưởng.** Thay đổi này mâu thuẫn với quy tắc nào, động tới phần nào, có làm chậm lộ trình không. Nếu làm yếu quy tắc về offline, an toàn, riêng tư, giấy phép hoặc nhánh chính thì phải nói rõ rủi ro.
3. **Tóm tắt và xin đồng ý.** Viết lại cách hiểu, liệt kê file md sẽ sửa, nội dung cũ và mới. Chờ chủ dự án đồng ý rõ ràng.
4. **Cập nhật file md.** Xem bảng "Đọc file nào" trong `CLAUDE.md` để biết nội dung nằm ở đâu. Sửa đúng chỗ đang ghi nội dung cũ, không viết thêm một đoạn mới mâu thuẫn với đoạn cũ. Tìm và sửa mọi file khác có nhắc tới nội dung đó, gồm cả danh sách việc trong `PROGRESS.md`.
5. **Rồi mới viết code** theo nội dung mới. Commit phần sửa file md trong cùng nhánh với chức năng, theo `GIT_WORKFLOW.md`.

Không cần quy trình này khi sửa lỗi (ghi lỗi vào `PROGRESS.md`), hoặc khi làm việc đã ghi sẵn trong file md. Nếu không chắc một yêu cầu có phải là thay đổi hay không thì hỏi.

Khi AI tự thấy nên thay đổi, cũng chỉ đề xuất và đi theo đúng các bước trên.
