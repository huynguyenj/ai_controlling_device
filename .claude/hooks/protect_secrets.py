"""Hook của Claude Code: không cho AI đọc khóa riêng, mật khẩu, chuỗi kết nối.

Có hai lớp, vì không thể đoán hết mọi cách viết lệnh:
    Trước khi chạy (PreToolUse): chặn lệnh nhắm vào file hay biến môi trường bí mật.
    Sau khi chạy (PostToolUse): tìm giá trị bí mật trong kết quả và thay bằng HIDDEN_TEXT
    trước khi AI nhìn thấy. Lớp này không quan tâm lệnh được viết thế nào.

Giới hạn đã biết: lệnh kết thúc bằng lỗi thì Claude Code không cho thay kết quả, và
giá trị bị biến đổi theo cách lạ thì không nhận ra được. Xem docs/SECURITY_SETUP.md.
Chủ dự án quản lý file này.
"""

import base64
import binascii
import glob
import json
import os
import re
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

Decision = tuple[str, str]

HIDDEN_TEXT = "[ĐÃ CHE]"
DENY_REASON = (
    "Liên quan tới file hoặc biến chứa thông tin bí mật. Không tìm cách khác để đọc. "
    "Cần biết tên biến thì xem .env.example, cần giá trị thì nhờ chủ dự án."
)

# Khớp tên file viết thường. Khớp ".env", "prod.env"; không khớp "process.env" (JavaScript).
SECRET_FILE_NAME = re.compile(
    r"""
    \.env(?:\..+)? | (?!process\.env$|import\.meta\.env$).+\.env
    | .+\.(?:pem|key|p12|pfx|jks|keystore|ppk|kdbx|p8|asc)
    | id_(?:rsa|dsa|ecdsa|ed25519)
    | \.?(?:credentials?|secrets?)(?:\.(?:json|ya?ml|toml|ini|txt|properties|xml))?
    | \.(?:netrc|pgpass|git-credentials|pypirc|npmrc|htpasswd) | _netrc
    | service[-_]?account.*\.json
    | appsettings\..+\.json
    """,
    re.VERBOSE,
)
# File mẫu chỉ có tên biến, không có giá trị thật, nên được đọc.
TEMPLATE_FILE_NAME = re.compile(r".+\.(?:example|sample|template|dist)(?:\.\w+)?")
SECRET_FOLDERS = {".ssh", ".aws", ".gnupg", ".kube", ".azure", "secrets", ".secrets"}
# "secrets" đứng một mình thường là tên thư viện Python, không phải file.
AMBIGUOUS_NAMES = {"secret", "secrets", "credential", "credentials"}

SECRET_VARIABLE = (
    r"\w*(?:SECRET|PASSW|PWD_|TOKEN|API_?KEY|PRIVATE_?KEY|DATABASE_URL|DB_URL"
    r"|CONNECTION|CONN_STR|CREDENTIAL)\w*"
)
START_OF_COMMAND = r"(?:^|[;&|\n(])\s*"
END_OF_COMMAND = r"\s*(?:$|[;&|\n)>])"
SECRET_COMMANDS = re.compile(
    "|".join(
        (
            # In toàn bộ biến môi trường: "env", "printenv X". Không khớp "env A=1 python app.py".
            rf"{START_OF_COMMAND}(?:env|set|export(?: -p)?|declare -[px]+){END_OF_COMMAND}",
            rf"{START_OF_COMMAND}printenv\b",
            r"\benv:(?:\s|$|\*|\\|/)|\bGetEnvironmentVariables?\b|\bos\.environ\b|/proc/\S*/environ",
            # In một biến có tên nhạy cảm: "$DB_PASSWORD", "${API_KEY}", "$env:TOKEN".
            rf"\$(?:env:|\{{)?{SECRET_VARIABLE}",
            # Lệnh được mã hóa để che nội dung.
            r"(?:powershell|pwsh)(?:\.exe)?\b.*\s-e(?:c|nc\w*)?\s|FromBase64String",
            r"\b(?:base64|xxd|openssl)\b.*\|\s*(?:ba|z|da)?sh\b",
            # Công cụ in ra thông tin đăng nhập đã lưu.
            r"\bgh\s+auth\s+(?:token|status\s.*(?:-t|--show-token))|\bgit\s+credential\b|\bcmdkey\b",
            r"\bkeyring\s+get\b|\buser-secrets\s+list\b|\bdocker[\s-]compose\b.*\bconfig\b",
            r"\bGet-StoredCredential\b|\bfind-(?:generic|internet)-password\b|\bdotenv\s+(?:list|get)\b",
        )
    ),
    re.IGNORECASE,
)

SHELL_TOOLS = {"Bash", "PowerShell", "Monitor"}
PATH_FIELDS = ("file_path", "notebook_path", "path", "glob")
NEW_CONTENT_FIELDS = ("content", "new_string", "new_source")
DOCUMENT_SUFFIXES = {".md", ".txt", ".rst", ".example", ".gitignore"}

SKIPPED_FOLDERS = {".git", ".venv", "node_modules", "__pycache__", "build", "dist"}
MAX_SCANNED_FILES = 20_000
MAX_BRACE_EXPANSIONS = 20
MAX_SECRET_FILE_BYTES = 1_000_000
# Che giá trị ngắn hơn sẽ làm hỏng kết quả bình thường, ví dụ mật khẩu "test".
MIN_SECRET_LENGTH = 8
# Giá trị của biến có tên bình thường chỉ bị che khi đủ dài và không phải một từ thường.
MIN_UNNAMED_SECRET_LENGTH = 12

# Dạng bí mật nhận ra được mà không cần biết trước giá trị.
KNOWN_SECRET_SHAPES = re.compile(
    r"""
    -----BEGIN[ ][A-Z ]*PRIVATE[ ]KEY-----.*?(?:-----END[ ][A-Z ]*PRIVATE[ ]KEY-----|\Z)
    | (?<=://)[^\s:/@]+:[^\s/@]+(?=@)                  # user:mật-khẩu@ trong địa chỉ kết nối
    | \b(?:password|pwd)=[^;\s'"]+(?=;)                # Password=...; trong chuỗi kết nối
    | \bgh[pousr]_[A-Za-z0-9]{30,} | \bgithub_pat_\w{30,}
    | \bAKIA[A-Z0-9]{16}\b | \bAIza[\w-]{30,} | \bsk-[\w-]{20,} | \bxox[abpr]-[\w-]{10,}
    | \beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]{10,}          # JWT
    """,
    re.VERBOSE | re.DOTALL | re.IGNORECASE,
)
BASE64_RUN = re.compile(r"[A-Za-z0-9+/=\r\n]{16,}")


def is_secret_path(path: str) -> bool:
    """Đường dẫn này có phải file hoặc nằm trong thư mục bí mật không. Chỉ xét tên."""
    parts = path.lower().replace("\\", "/").split("/")
    if SECRET_FOLDERS & set(parts[:-1]):
        return True
    file_name = parts[-1].rstrip(". ")  # Windows bỏ qua dấu chấm và khoảng trắng ở cuối tên
    if TEMPLATE_FILE_NAME.fullmatch(file_name):
        return False
    return bool(SECRET_FILE_NAME.fullmatch(file_name))


def check_tool_call(tool_name: str, tool_input: dict, directory: Path) -> Decision | None:
    """Quyết định trước khi công cụ chạy: deny, ask, hoặc None nếu không can thiệp."""
    if tool_name in SHELL_TOOLS:
        command = str(tool_input.get("command", ""))
        reads_hidden_files = tool_name == "PowerShell"
        is_denied = SECRET_COMMANDS.search(command) or _mentions_secret_file(
            command, directory, reads_hidden_files
        )
        return ("deny", DENY_REASON) if is_denied else None

    if tool_name.startswith("mcp__"):
        is_denied = any(
            _mentions_secret_file(text, directory) for text in _iterate_strings(tool_input)
        )
        return ("deny", DENY_REASON) if is_denied else None

    for field in PATH_FIELDS:
        path = str(tool_input.get(field) or "")
        if path and _points_to_secret(path, directory):
            return "deny", DENY_REASON

    # Viết một script đọc .env rồi chạy nó là cách vòng dễ nghĩ tới nhất, nên phải hỏi.
    target = Path(str(tool_input.get("file_path") or tool_input.get("notebook_path") or ""))
    new_content = "\n".join(str(tool_input.get(field) or "") for field in NEW_CONTENT_FIELDS)
    is_document = target.suffix.lower() in DOCUMENT_SUFFIXES or target.name == ".gitignore"
    if not is_document and _mentions_secret_file(new_content, directory):
        return "ask", "Đoạn code này nhắc tới file bí mật. Chỉ đồng ý nếu ứng dụng thật sự cần."
    return None


def redact_tool_output(response: object, directory: Path) -> object:
    """Trả về bản sao của kết quả, mọi giá trị bí mật đã được che, giữ nguyên cấu trúc."""
    secret_values = _load_secret_values(directory)
    return _map_strings(response, lambda text: _redact_text(text, secret_values))


def _mentions_secret_file(text: str, directory: Path, reads_hidden_files: bool = False) -> bool:
    r"""Đoạn lệnh có nhắc tới file bí mật không, kể cả khi tên bị viết tách ra.

    Cách làm:
        1. Bỏ dấu nháy và ký tự thoát, để `".e"nv` và `.e\nv` trở lại thành `.env`.
           Dấu `\` có hai nghĩa (ký tự thoát của Bash, dấu ngăn thư mục của Windows),
           nên xét cả hai cách hiểu.
        2. Cắt thành từng từ tại khoảng trắng và dấu câu của shell.
        3. Xét từng từ như một đường dẫn.

    Ví dụ:
        "git show HEAD:.env" -> có từ ".env" -> True
    """
    without_quotes = _expand_braces(re.sub(r"[\"'`^]", "", text))
    for readable_text in (without_quotes.replace("\\", ""), without_quotes.replace("\\", "/")):
        for word in re.split(r"[\s;|&<>()=,@:{}]+", readable_text):
            if word and _points_to_secret(word, directory, reads_hidden_files):
                return True
    return False


def _expand_braces(text: str) -> str:
    """Viết đầy đủ các tên dùng ngoặc nhọn của shell: "cat .{e,x}nv" -> "cat .env .xnv"."""
    for _ in range(MAX_BRACE_EXPANSIONS):
        match = re.search(r"([^\s{},]*)\{([^\s{}]*,[^\s{}]*)\}([^\s{}]*)", text)
        if not match:
            break
        names = (f"{match[1]}{option}{match[3]}" for option in match[2].split(","))
        text = text[: match.start()] + " ".join(names) + text[match.end() :]
    return text


def _points_to_secret(path: str, directory: Path, reads_hidden_files: bool = False) -> bool:
    """Xét cả tên viết ra, file mà ký tự đại diện khớp tới, và đích của liên kết."""
    if path.lower() in AMBIGUOUS_NAMES:
        return (directory / path).exists()
    if is_secret_path(path):
        return True
    try:
        expanded_path = Path(path).expanduser()
        if re.search(r"[*?\[]", path):
            # "*.pem" được coi là bí mật dù chưa có file nào khớp.
            if is_secret_path(re.sub(r"[*?]+", "x", path)):
                return True
            starts_with_dot = expanded_path.name.startswith(".")
            matches = glob.glob(
                str(expanded_path),
                root_dir=directory,
                include_hidden=starts_with_dot or reads_hidden_files,
            )
            return any(is_secret_path(match) for match in matches)
        full_path = directory / expanded_path
        return full_path.is_symlink() and is_secret_path(os.path.realpath(full_path))
    except (OSError, ValueError, RuntimeError):
        return False  # không phải đường dẫn hợp lệ, ví dụ một đoạn chữ quá dài


def _load_secret_values(directory: Path) -> list[str]:
    """Đọc các file bí mật trong dự án để biết cần che những chuỗi nào, dài xếp trước."""
    values: set[str] = set()
    for secret_file in _find_secret_files(directory):
        try:
            content = secret_file.read_bytes()[:MAX_SECRET_FILE_BYTES].decode(
                "utf-8", errors="ignore"
            )
        except OSError:
            continue
        values.update(_extract_values(content))

    # Thêm các dạng biến đổi đơn giản. Base64 được xử lý riêng trong _redact_text.
    for value in tuple(values):
        values.update((value[::-1], value.encode().hex(), json.dumps(value)[1:-1]))
    # Che chuỗi dài trước, để không còn sót phần đuôi của một chuỗi chứa chuỗi ngắn hơn.
    return sorted(values, key=len, reverse=True)


def _find_secret_files(directory: Path) -> Iterator[Path]:
    scanned_files = 0
    for folder, subfolders, file_names in os.walk(directory):
        subfolders[:] = [name for name in subfolders if name not in SKIPPED_FOLDERS]
        for file_name in file_names:
            scanned_files += 1
            if scanned_files > MAX_SCANNED_FILES:
                return
            if is_secret_path(os.path.relpath(os.path.join(folder, file_name), directory)):
                yield Path(folder) / file_name


def _extract_values(content: str) -> Iterator[str]:
    """Lấy giá trị từ các dòng TÊN=giá trị, "tên": "giá trị", hoặc nguyên dòng của file khóa."""
    for line in content.splitlines():
        assignment = re.match(
            r"""\s*(?:export\s+)?["']?([\w.:-]+)["']?\s*[=:]\s*(.+?)\s*,?\s*$""", line
        )
        if not assignment:
            if len(line.strip()) >= MIN_SECRET_LENGTH and not line.startswith(("#", "-----")):
                yield line.strip()
            continue
        name, value = assignment[1], assignment[2].strip("\"'")
        is_named_secret = re.search(SECRET_VARIABLE, name, re.IGNORECASE)
        looks_random = len(value) >= MIN_UNNAMED_SECRET_LENGTH and re.search(r"[^A-Za-z\s]", value)
        if len(value) >= MIN_SECRET_LENGTH and (is_named_secret or looks_random):
            yield value
        # Mật khẩu nằm trong địa chỉ kết nối cũng phải được che khi đứng riêng.
        password = re.search(
            r"://[^\s:/@]+:([^\s/@]+)@|(?:password|pwd)=([^;\s]+)", value, re.IGNORECASE
        )
        if password and len(password[1] or password[2]) >= MIN_SECRET_LENGTH:
            yield password[1] or password[2]


def _redact_text(text: str, secret_values: list[str]) -> str:
    for value in secret_values:
        text = text.replace(value, HIDDEN_TEXT)
    text = KNOWN_SECRET_SHAPES.sub(HIDDEN_TEXT, text)
    if not secret_values:
        return text
    # Bí mật bị tách thành từng ký tự ("G i a") thì không biết chính xác chỗ nào, nên che tất cả.
    compact_text = "".join(text.split())
    if any(value in compact_text and value not in text for value in secret_values):
        return HIDDEN_TEXT
    return BASE64_RUN.sub(
        lambda match: HIDDEN_TEXT if _hides_secret(match[0], secret_values) else match[0], text
    )


def _hides_secret(encoded_text: str, secret_values: list[str]) -> bool:
    """Giải mã base64 rồi xem bên trong có giá trị bí mật không.

    Thử bỏ 0-3 ký tự đầu, vì đoạn bắt được có thể dính chữ đứng trước nó.
    """
    compact_text = re.sub(r"[\r\n=]", "", encoded_text)
    for offset in range(4):
        candidate = compact_text[offset:]
        candidate = candidate[: len(candidate) - (len(candidate) % 4 == 1)]
        try:
            decoded = base64.b64decode(candidate + "=" * (-len(candidate) % 4))
        except (binascii.Error, ValueError):
            continue
        if any(value.encode() in decoded for value in secret_values):
            return True
    return False


def _iterate_strings(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _iterate_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _iterate_strings(item)


def _map_strings(value: object, change: Callable[[str], str]) -> object:
    if isinstance(value, str):
        return change(value)
    if isinstance(value, dict):
        return {key: _map_strings(item, change) for key, item in value.items()}
    if isinstance(value, list):
        return [_map_strings(item, change) for item in value]
    return value


def _handle_event(event: dict) -> dict | None:
    """Trả về phần trả lời cho Claude Code, None nếu không can thiệp."""
    directory = Path(event["cwd"])
    if event["hook_event_name"] == "PreToolUse":
        decision = check_tool_call(event["tool_name"], event["tool_input"], directory)
        if not decision:
            return None
        return {"permissionDecision": decision[0], "permissionDecisionReason": decision[1]}

    response = event.get("tool_response")
    # Phiên có thể đang đứng trong thư mục con, nên luôn tìm file bí mật từ gốc dự án.
    project_directory = Path(os.environ.get("CLAUDE_PROJECT_DIR") or directory)
    try:
        redacted = redact_tool_output(response, project_directory)
    except (OSError, ValueError, RecursionError):
        redacted = _map_strings(response, lambda _: "[Không kiểm tra được kết quả nên đã che]")
    return {"updatedToolOutput": redacted} if redacted != response else None


def main() -> int:
    try:
        # Đọc byte rồi giải mã UTF-8, vì Windows có thể dùng bảng mã khác cho stdin.
        event = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        answer = _handle_event(event)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as error:
        # Mã 2 nghĩa là chặn. Không đọc được thì chặn, không cho qua.
        sys.stderr.write(f"protect_secrets: khong kiem tra duoc ({type(error).__name__})")
        return 2
    if answer:
        output = {"hookEventName": event["hook_event_name"]} | answer
        sys.stdout.write(json.dumps({"hookSpecificOutput": output}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
