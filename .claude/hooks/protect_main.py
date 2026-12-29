"""Hook của Claude Code: chặn AI tác động lên nhánh chính và buộc hỏi trước khi push.

Claude Code chạy file này trước mỗi lệnh Bash hoặc PowerShell, gửi thông tin lệnh
dạng JSON qua stdin. Kết quả có ba loại:
    deny  chặn hẳn
    ask   hiện hộp hỏi chủ dự án
    None  không can thiệp, theo quyền thông thường

Đây là lớp chặn nhầm lẫn, không phải hàng rào tuyệt đối: một chương trình khác gọi
git từ bên trong nó thì hook không thấy được. Chủ dự án quản lý file này.
"""

import json
import re
import shlex
import subprocess
import sys

Decision = tuple[str, str]

PROTECTED_BRANCHES = {"main", "master"}

# Cùng quy tắc với GIT_WORKFLOW.md mục 3. Khớp "feature/actions-open-app",
# không khớp "fix-bug" hay "feature/update".
BRANCH_NAME = re.compile(
    r"(?:feature|fix|refactor|perf|test|docs|chore)/"
    r"(?:core|audio|stt|router|guard|actions|tts|brain|web|habits|ui|project)"
    r"(?:-[a-z0-9]+)+"
)
MAX_BRANCH_NAME_LENGTH = 50

READ_ONLY_COMMANDS = {
    "status", "log", "diff", "show", "rev-parse", "ls-files", "ls-tree", "blame", "grep",
    "describe", "merge-base", "check-ignore", "cat-file", "shortlog", "help", "version", "init",
}  # fmt: skip

# Những lệnh thay đổi nhánh đang đứng, nên bị cấm khi đang ở nhánh chính.
BRANCH_CHANGING_COMMANDS = {
    "commit",
    "merge",
    "rebase",
    "reset",
    "cherry-pick",
    "revert",
    "am",
    "pull",
}

SHELLS = {"bash", "sh", "zsh", "pwsh", "powershell", "cmd", "eval"}


def decide(command: str, current_branch: str | None) -> Decision | None:
    """Quyết định cho một dòng lệnh, có thể gồm nhiều lệnh nối nhau.

    Cách làm:
        1. Tách dòng lệnh thành từng lệnh nhỏ theo &&, ||, ;, |, ngoặc, xuống dòng.
        2. Xét từng lệnh nhỏ. Lệnh bên trong `bash -c "..."` được tách tiếp.
        3. Lấy kết quả nghiêm ngặt nhất: deny, rồi ask, rồi None.

    Args:
        command: Nguyên văn dòng lệnh AI muốn chạy.
        current_branch: Nhánh đang đứng, None nếu không ở trong kho Git.
    """
    decisions = _find_risky_text(command)
    try:
        simple_commands = _split_commands(command)
    except ValueError:  # dấu nháy không khép, không phân tích được
        if re.search(r"\b(?:git|gh)\b", command):
            decisions.append(("ask", "Không phân tích được lệnh Git này."))
        simple_commands = []

    for words in simple_commands:
        decision = _decide_simple_command(words, current_branch)
        if decision:
            decisions.append(decision)

    for strictest_first in ("deny", "ask"):
        for decision in decisions:
            if decision[0] == strictest_first:
                return decision
    return None


def _find_risky_text(command: str) -> list[Decision]:
    """Tìm dấu hiệu rủi ro chỉ cần nhìn vào chữ, không cần tách lệnh."""
    decisions: list[Decision] = []
    if ".claude" in command.replace(".claude/hooks/test_", ""):
        decisions.append(("ask", "Lệnh động tới cấu hình .claude của chủ dự án."))
    if re.search(r"(?:^|[\s/\\\"'])\.git(?:$|[\s/\\\"'])", command):
        decisions.append(("ask", "Lệnh động thẳng vào thư mục .git."))
    if re.search(r"(?:\$\(|`)\s*(?:git|gh)\b", command):
        decisions.append(("ask", "Lệnh Git nằm trong lệnh khác, hãy chạy tách riêng."))
    return decisions


def _split_commands(command: str) -> list[list[str]]:
    """Tách thành danh sách lệnh, mỗi lệnh là danh sách từ. Chữ trong dấu nháy giữ nguyên."""
    separators = "();|&\n"
    lexer = shlex.shlex(command, posix=True, punctuation_chars=separators)
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""

    commands: list[list[str]] = [[]]
    for word in lexer:
        if word and all(character in separators for character in word):
            commands.append([])
        else:
            commands[-1].append(word)
    return [words for words in commands if words]


def _decide_simple_command(words: list[str], current_branch: str | None) -> Decision | None:
    # Bỏ phần gán biến môi trường và các từ bọc ngoài: "A=1 env git push" -> "git push".
    while words and (
        re.match(r"\w+=", words[0]) or words[0] in {"env", "sudo", "command", "exec", "time"}
    ):
        words = words[1:]
    if not words:
        return None

    program = re.split(r"[/\\]", words[0])[-1].lower().removesuffix(".exe")
    arguments = words[1:]
    if program in SHELLS:
        inner_commands = [word for word in arguments if re.search(r"\b(?:git|gh)\b", word)]
        # cmd /c git push: các từ nằm rời nhau nên phải ghép lại.
        inner_text = (
            " ".join(arguments[1:]) if "git" in inner_commands else "\n".join(inner_commands)
        )
        return decide(inner_text, current_branch) if inner_text else None
    if program == "gh":
        return _decide_github(arguments)
    if program == "git":
        return _decide_git(arguments, current_branch)
    return None


def _decide_github(arguments: list[str]) -> Decision | None:
    if arguments[:1] and arguments[0] in {"api", "repo", "ruleset", "auth", "secret"}:
        return "deny", "Lệnh gh này có thể thay đổi kho. Chủ dự án tự thực hiện."
    if arguments[:2] == ["pr", "merge"]:
        return "deny", "Chỉ chủ dự án được merge pull request."
    if (
        arguments[:1] == ["pr"]
        and arguments[1:2]
        and arguments[1] in {"view", "list", "diff", "checks", "status"}
    ):
        return None
    return "ask", "Lệnh gh cần chủ dự án đồng ý."


def _decide_git(arguments: list[str], current_branch: str | None) -> Decision | None:  # noqa: C901
    if not arguments:
        return None
    if arguments[0].startswith("-") and arguments[0] not in {"--version", "--help", "--no-pager"}:
        return "deny", "Không dùng tùy chọn đứng trước lệnh Git như -C hay -c."
    if arguments[0] == "--no-pager":
        arguments = arguments[1:]

    subcommand, options = arguments[0], arguments[1:]
    if subcommand in READ_ONLY_COMMANDS or subcommand.startswith("--"):
        return None
    if subcommand in BRANCH_CHANGING_COMMANDS and current_branch in PROTECTED_BRANCHES:
        return (
            "deny",
            f"Đang ở {current_branch}. Hãy tạo nhánh chức năng trước, bằng một lệnh riêng.",
        )
    if subcommand == "push":
        return _decide_push(options, current_branch)
    if subcommand in {"switch", "checkout"}:
        return _decide_switch(options)
    if subcommand == "branch":
        return _decide_branch(options)
    if subcommand == "commit":
        return _decide_commit(options)
    if subcommand == "add":
        adds_everything = {".", "-A", "--all", "-f", "--force", "*"} & set(options)
        return ("deny", "Thêm từng file cụ thể, không thêm tất cả.") if adds_everything else None
    if subcommand == "fetch":
        has_refspec = any(":" in option for option in options)
        return ("deny", "fetch kèm refspec có thể ghi đè nhánh.") if has_refspec else None
    if subcommand == "remote":
        return None if options in ([], ["-v"]) else ("deny", "Chủ dự án quản lý remote.")
    if subcommand == "config":
        is_reading = bool({"--get", "--list", "-l"} & set(options))
        return None if is_reading else ("deny", "Chủ dự án quản lý cấu hình Git.")
    if subcommand in {"update-ref", "symbolic-ref", "filter-branch"}:
        return "deny", "Lệnh này ghi thẳng vào lịch sử hoặc nhánh."
    return "ask", f"git {subcommand} cần chủ dự án đồng ý."


def _decide_push(options: list[str], current_branch: str | None) -> Decision:
    """Chỉ nhận đúng dạng `git push [-u] origin <nhánh đang đứng>`, còn lại đều chặn.

    Lý do: có quá nhiều cách viết để push lên main (+main, HEAD:main, --all...).
    Liệt kê một dạng được phép chắc chắn hơn liệt kê mọi dạng bị cấm.
    """
    targets = [option for option in options if option not in {"-u", "--set-upstream"}]
    if current_branch in PROTECTED_BRANCHES or targets != ["origin", current_branch]:
        return "deny", "Chỉ được dùng: git push -u origin <nhánh chức năng đang đứng>."
    if not _is_valid_branch_name(targets[1]):
        return "deny", "Tên nhánh không đúng quy tắc trong GIT_WORKFLOW.md."
    return "ask", f"Push lên origin/{current_branch}?"


def _decide_commit(options: list[str]) -> Decision | None:
    # "-am" là "-a" gộp với "-m": commit cả những thay đổi AI không tạo ra.
    if any(option == "--all" or re.fullmatch(r"-[b-z]*a[a-z]*", option) for option in options):
        return "deny", "Thêm từng file cụ thể rồi commit, không commit tất cả."
    risky_options = {"--amend", "--no-verify", "-n"} & set(options)
    return ("ask", "Sửa commit cũ hoặc bỏ qua kiểm tra.") if risky_options else None


def _decide_switch(options: list[str]) -> Decision | None:
    if {"-C", "-B", "-f", "--force", "--force-create", "--discard-changes"} & set(options):
        return "deny", "Tùy chọn này ghi đè nhánh hoặc bỏ thay đổi chưa commit."
    for create_option in ("-c", "-b", "--create"):
        if create_option in options:
            new_branch = "".join(options[options.index(create_option) + 1 :][:1])
            is_valid = _is_valid_branch_name(new_branch)
            return (
                None
                if is_valid
                else ("deny", "Tên nhánh không đúng quy tắc trong GIT_WORKFLOW.md.")
            )
    if PROTECTED_BRANCHES & set(options):
        return "deny", "AI không làm việc trên nhánh chính."
    is_branch_only = len(options) == 1 and _is_valid_branch_name(options[0])
    return None if is_branch_only else ("ask", "Lệnh này có thể bỏ thay đổi chưa commit.")


def _decide_branch(options: list[str]) -> Decision | None:
    if set(options) <= {"-a", "-r", "-v", "-vv", "--list", "--show-current", "--all"}:
        return None
    if PROTECTED_BRANCHES & set(options) or {"-f", "--force", "-M", "-C"} & set(options):
        return "deny", "Không đổi, ghi đè hay xóa nhánh chính."
    return "ask", "Tạo, đổi tên hoặc xóa nhánh cần chủ dự án đồng ý."


def _is_valid_branch_name(branch_name: str) -> bool:
    return len(branch_name) <= MAX_BRANCH_NAME_LENGTH and bool(BRANCH_NAME.fullmatch(branch_name))


def _read_current_branch(directory: str) -> str | None:
    # symbolic-ref vẫn trả lời đúng khi kho chưa có commit nào.
    result = subprocess.run(
        ["git", "symbolic-ref", "--short", "HEAD"],
        cwd=directory, capture_output=True, text=True, check=False,
    )  # fmt: skip
    return result.stdout.strip() or None


def main() -> int:
    try:
        # Đọc byte rồi giải mã UTF-8, vì Windows có thể dùng bảng mã khác cho stdin.
        event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        decision = decide(event["tool_input"]["command"], _read_current_branch(event["cwd"]))
    except (ValueError, KeyError, TypeError, OSError) as error:
        # Mã 2 nghĩa là chặn lệnh. Không đọc được thì chặn, không cho qua.
        sys.stderr.write(f"protect_main: khong doc duoc lenh ({type(error).__name__})")
        return 2

    if decision:
        permission, reason = decision
        output = {
            "hookEventName": "PreToolUse",
            "permissionDecision": permission,
            "permissionDecisionReason": reason,
        }
        # json.dumps mặc định chỉ dùng ký tự ASCII nên không lỗi bảng mã trên Windows.
        sys.stdout.write(json.dumps({"hookSpecificOutput": output}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
