"""Bản thử: nhận câu gọi và khớp lệnh quen, không dùng LLM, không cần mạng.

Khi dựng dự án, tách file này vào `src/assistant/router/` theo CODE_STYLE.md và
chuyển mọi danh sách bên dưới sang `config/`. Router chỉ cho biết người dùng muốn
gì. Hành động có được phép hay phải hỏi lại là việc của `guard`.
"""

import re
import unicodedata

from rapidfuzz import fuzz, process

WAKE_PHRASES = ("ê bro", "hey friend", "trợ lý ơi")

# Cách gọi của người dùng (gồm cả cách STT hay nghe lệch) -> tên cố định trong hệ thống.
APP_NAME_BY_ALIAS = {
    "chrome": "chrome",
    "notepad": "notepad",
    "vs code": "vscode",
    "vi ét cốt": "vscode",
    "máy tính bỏ túi": "calculator",
}
FOLDER_NAME_BY_ALIAS = {"tải xuống": "downloads", "tài liệu": "documents"}

# Điểm giống nhau 0-100. 80 đủ để "vi ét cốc" ra "vi ét cốt" mà "powershell" không
# bị nhầm thành ứng dụng khác. Đo lại bằng bộ câu thử ở giai đoạn 1.
MIN_MATCH_SCORE = 80

MAX_VOLUME_PERCENT = 100

# Từ đệm ở cuối câu không làm thay đổi ý nghĩa: "mở chrome đi nhé" -> "mở chrome".
TRAILING_FILLER = re.compile(r"(?: (?:đi|nhé|nha|giúp tôi|giùm tôi))+$")

# Thứ tự quan trọng: mẫu cụ thể đứng trước, mẫu "mở/bật <gì đó>" đứng cuối.
# Nếu không, "bật tiếng" sẽ bị hiểu là mở ứng dụng tên "tiếng".
COMMAND_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    (re.compile(pattern), action_name)
    for pattern, action_name in (
        (r"tắt tiếng", "mute"),
        (r"(?:bật|mở) tiếng", "unmute"),
        (r"(?:dừng|tạm dừng|tắt) nhạc", "pause_media"),
        (r"phát tiếp|(?:bật|mở|phát) nhạc", "play_media"),
        (r"chụp màn hình", "take_screenshot"),
        (r"khóa (?:máy|màn hình)", "lock_screen"),
        (r"tắt máy(?: tính)?", "shutdown"),
        # Khớp "âm lượng 50%", "chỉnh âm lượng 50". Không khớp "âm lượng to lên".
        (r"(?:đặt |chỉnh )?âm lượng (?P<level_percent>\d+)(?: ?%| phần trăm)?", "set_volume"),
        (r"mở thư mục (?P<folder_name>.+)", "open_folder"),
        (r"đóng (?P<app_name>.+)", "close_app"),
        (r"chuyển sang (?P<app_name>.+)", "switch_app"),
        (r"(?:mở|bật) (?P<app_name>.+)", "open_app"),
    )
)

# Kiểu đặt dấu mới -> kiểu cũ, chỉ khi cặp nguyên âm đứng cuối từ ("khoá" -> "khóa").
TONE_VARIANTS = {
    "oá": "óa", "oà": "òa", "oả": "ỏa", "oã": "õa", "oạ": "ọa",
    "oé": "óe", "oè": "òe", "oẻ": "ỏe", "oẽ": "õe", "oẹ": "ọe",
}  # fmt: skip


def normalize_text(text: str) -> str:
    """Đưa các cách viết khác nhau của cùng một câu về một dạng duy nhất.

    Vấn đề:
        Cùng là "khóa" nhưng có thể được viết "khoá", hoặc lưu bằng ký tự Unicode
        dạng tách rời. Nhìn giống nhau mà so sánh chuỗi lại ra khác nhau.

    Cách làm:
        1. Gộp ký tự Unicode về dạng NFC, đổi thành chữ thường.
        2. Thay dấu câu bằng khoảng trắng (giữ "%" cho âm lượng), gộp khoảng trắng.
        3. Đổi cách đặt dấu ở cuối từ về kiểu cũ.

    Ví dụ:
        "Khoá  máy!" -> "khóa máy"
    """
    composed = unicodedata.normalize("NFC", text).lower()
    words = re.sub(r"[^\w%]", " ", composed).split()
    return " ".join(
        word[:-2] + TONE_VARIANTS.get(word[-2:], word[-2:]) if len(word) > 1 else word
        for word in words
    )


def extract_command(spoken_text: str) -> str | None:
    """Lấy phần lệnh đứng sau câu gọi.

    Returns:
        Phần lệnh; chuỗi rỗng nếu người dùng chỉ gọi tên (khi đó trợ lý chào lại);
        None nếu câu không bắt đầu bằng câu gọi và phải bị bỏ qua.
    """
    normalized_text = normalize_text(spoken_text)
    for wake_phrase in WAKE_PHRASES:
        # Thêm khoảng trắng để "ê bro" không khớp với "ê brown".
        if f"{normalized_text} ".startswith(f"{wake_phrase} "):
            return normalized_text[len(wake_phrase) :].strip()
    return None


def match_command(command_text: str) -> tuple[str, dict[str, str | int]] | None:
    """Khớp câu lệnh với các mẫu quen thuộc.

    Returns:
        (tên hành động, tham số). None nếu không khớp, hoặc tham số không hợp lệ,
        ví dụ ứng dụng lạ hay âm lượng trên 100.
    """
    normalized_command = TRAILING_FILLER.sub("", normalize_text(command_text))
    for pattern, action_name in COMMAND_PATTERNS:
        match = pattern.fullmatch(normalized_command)
        if match:
            arguments = _resolve_arguments(match.groupdict())
            return None if arguments is None else (action_name, arguments)
    return None


def _resolve_arguments(raw_arguments: dict[str, str]) -> dict[str, str | int] | None:
    """Đổi chữ người dùng nói thành giá trị hệ thống hiểu. None nếu có giá trị không hợp lệ."""
    resolved: dict[str, str | int] = {}
    for argument_name, raw_value in raw_arguments.items():
        value: str | int | None
        if argument_name == "level_percent":
            # Từ chối thay vì hạ xuống 100: nghe nhầm thành 500 không được làm loa to hết cỡ.
            value = int(raw_value) if int(raw_value) <= MAX_VOLUME_PERCENT else None
        elif argument_name == "folder_name":
            value = _find_by_alias(raw_value, FOLDER_NAME_BY_ALIAS)
        else:
            value = _find_by_alias(raw_value, APP_NAME_BY_ALIAS)
        if value is None:
            return None
        resolved[argument_name] = value
    return resolved


def _find_by_alias(spoken_name: str, name_by_alias: dict[str, str]) -> str | None:
    """Tìm tên gần giống nhất, chấp nhận sai lệch nhỏ do STT nghe nhầm."""
    best_match = process.extractOne(
        spoken_name, name_by_alias.keys(), scorer=fuzz.ratio, score_cutoff=MIN_MATCH_SCORE
    )
    return name_by_alias[best_match[0]] if best_match else None
