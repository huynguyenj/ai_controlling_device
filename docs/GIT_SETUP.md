# Thiết lập Git cho chủ dự án

Dành cho chủ dự án, AI không cần đọc khi làm việc hằng ngày. `GIT_WORKFLOW.md` chỉ là hướng dẫn, AI vẫn có thể làm sai. Các lớp dưới đây chặn bằng kỹ thuật và do chủ dự án quản lý.

## Lớp 1: Hook trong Claude Code

- `.claude/hooks/protect_main.py` đọc mọi lệnh Bash và PowerShell trước khi chạy. Nó chặn commit khi đang ở nhánh chính, chặn mọi cách push khác dạng `git push -u origin <nhánh đang đứng>`, và hiện hộp hỏi cho các việc "Phải hỏi" trong `GIT_WORKFLOW.md`.
- `.claude/settings.json` bật hook này. Cần có Python trong PATH. Hook lỗi thì lệnh bị chặn, không được cho qua.

Kiểm tra sau khi cài, khi đang ở nhánh chính: bảo Claude Code chạy `git commit --dry-run` và `git push --dry-run origin master`. Cả hai phải bị chặn.

Hook chặn được nhầm lẫn thông thường, không phải hàng rào tuyệt đối. Ví dụ, một script tự gọi Git bên trong thì hook không thấy.

## Lớp 2: Bảo vệ nhánh trên GitHub

Vào **Settings → Rules → Rulesets** của kho, tạo ruleset cho nhánh chính, bật bắt buộc dùng pull request và chặn force push. Kho riêng tư cần gói GitHub trả phí, kho công khai thì miễn phí.

AI dùng chung tài khoản Git với chủ dự án, nên GitHub không phân biệt được hai bên. Lớp này chặn push thẳng kể cả khi hook bị bỏ qua.

## Lần đầu tạo kho

Nhánh chính phải có ít nhất một commit trước khi AI tạo nhánh. Chủ dự án tự chạy trong terminal, không qua Claude Code:

```bash
git init -b master
git add .gitignore .claude docs prototype CLAUDE.md CODE_STYLE.md GIT_WORKFLOW.md DIAGRAMS.md PROGRESS.md
git status                     # xem lại danh sách trước khi commit
git commit -m "chore(project): khởi tạo dự án"
git remote add origin <địa chỉ kho>
git push -u origin master
```
