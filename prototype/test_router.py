"""Test cho bản thử nhận câu gọi và khớp lệnh quen."""

import unicodedata

import pytest
from router import extract_command, match_command


@pytest.mark.parametrize(
    ("spoken_text", "expected_command"),
    [
        ("Trợ lý ơi, mở Chrome.", "mở chrome"),
        ("Ê bro, mở Chrome", "mở chrome"),
        ("Hey friend", ""),
        ("Ê bro!", ""),
        (unicodedata.normalize("NFD", "Trợ lý ơi, mở Chrome"), "mở chrome"),
    ],
)
def test_wake_phrase_at_start_returns_rest(spoken_text: str, expected_command: str) -> None:
    assert extract_command(spoken_text) == expected_command


@pytest.mark.parametrize(
    "spoken_text",
    [
        "hôm nay trời đẹp",
        "Trợ lý giám đốc vừa gọi",
        "bro mở Chrome",
        "tôi gọi ê bro rồi",
        "ê brown mở chrome",
        "",
    ],
)
def test_speech_without_wake_phrase_returns_none(spoken_text: str) -> None:
    assert extract_command(spoken_text) is None


@pytest.mark.parametrize(
    ("command_text", "expected"),
    [
        ("mở chrome", ("open_app", {"app_name": "chrome"})),
        ("mở chrome đi", ("open_app", {"app_name": "chrome"})),
        ("mở vi ét cốc", ("open_app", {"app_name": "vscode"})),
        ("đóng chrome", ("close_app", {"app_name": "chrome"})),
        ("chuyển sang chrome", ("switch_app", {"app_name": "chrome"})),
        ("âm lượng 50%", ("set_volume", {"level_percent": 50})),
        ("chỉnh âm lượng 30 phần trăm", ("set_volume", {"level_percent": 30})),
        ("tắt tiếng", ("mute", {})),
        ("bật tiếng", ("unmute", {})),
        ("dừng nhạc", ("pause_media", {})),
        ("phát tiếp", ("play_media", {})),
        ("mở thư mục tải xuống", ("open_folder", {"folder_name": "downloads"})),
        ("chụp màn hình", ("take_screenshot", {})),
        ("khóa máy", ("lock_screen", {})),
        ("khoá máy", ("lock_screen", {})),
        ("tắt máy", ("shutdown", {})),
    ],
)
def test_known_command_returns_action(command_text: str, expected: tuple[str, dict]) -> None:
    assert match_command(command_text) == expected


@pytest.mark.parametrize(
    "command_text",
    [
        "âm lượng 500",
        "mở file báo cáo tuần trước",
        "mở powershell",
        "đóng mọi thứ",
        "đừng tắt máy",
        "",
    ],
)
def test_unknown_or_invalid_command_returns_none(command_text: str) -> None:
    assert match_command(command_text) is None
