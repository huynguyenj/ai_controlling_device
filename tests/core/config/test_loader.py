"""Test đọc file cấu hình."""

from pathlib import Path

import pytest

from assistant.core.config.loader import load_settings
from assistant.core.config.schemas import LogLevel
from assistant.core.diagnostics.errors import ConfigError

PROJECT_SETTINGS_PATH = Path(__file__).parents[3] / "config" / "settings.toml"

VALID_TOML = """\
[user]
name = "Huy"

[log]
level = "INFO"
folder = "logs"
[audio]
microphone = ""
"""


def write_settings(folder: Path, toml_text: str, encoding: str = "utf-8") -> Path:
    settings_path = folder / "settings.toml"
    settings_path.write_text(toml_text, encoding=encoding)
    return settings_path


def test_project_settings_file_is_valid() -> None:
    assert load_settings(PROJECT_SETTINGS_PATH).user.name


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_valid_file_returns_settings(tmp_path: Path, encoding: str) -> None:
    settings = load_settings(write_settings(tmp_path, VALID_TOML, encoding))

    assert settings.user.name == "Huy"
    assert settings.log.level is LogLevel.INFO
    assert settings.log.folder == Path("logs")


@pytest.mark.parametrize(
    ("old_text", "new_text", "expected_message"),
    [
        ('"Huy"', '"  "', "- Dòng 2, mục 'user.name': không được để trống (đang ghi: '  ')"),
        ('"Huy"', "5", "- Dòng 2, mục 'user.name': phải là chữ đặt trong dấu ngoặc kép"),
        ("name", "nam", "- Dòng 2, mục 'user.nam': không có mục nào tên như vậy"),
        ('name = "Huy"', "", "- Dòng 1, mục 'user.name': thiếu mục này"),
        ('[user]\nname = "Huy"', "", "- Mục 'user': thiếu mục này"),
        ("[log]", "[logs]", "- Dòng 4, mục 'logs': không có mục nào tên như vậy"),
        ('[user]\nname = "Huy"', "user = 5", "- Dòng 1, mục 'user': phải là một nhóm"),
        ('"INFO"', '"LOUD"', "'DEBUG', 'INFO', 'WARNING', 'ERROR' (đang ghi: 'LOUD')"),
        ('"logs"', "5", "- Dòng 6, mục 'log.folder': phải là đường dẫn"),
        ('"Huy"', "Huy", "sai cú pháp: Invalid value (at line 2"),
    ],
)
def test_wrong_value_reports_line_and_reason(
    tmp_path: Path, old_text: str, new_text: str, expected_message: str
) -> None:
    settings_path = write_settings(tmp_path, VALID_TOML.replace(old_text, new_text, 1))

    with pytest.raises(ConfigError) as raised:
        load_settings(settings_path)

    assert expected_message in str(raised.value)


def test_many_wrong_values_are_reported_together(tmp_path: Path) -> None:
    toml_text = VALID_TOML.replace('"Huy"', '""').replace('"INFO"', '"LOUD"')

    with pytest.raises(ConfigError, match="có 2 chỗ sai"):
        load_settings(write_settings(tmp_path, toml_text))


def test_missing_file_raises_config_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="Không tìm thấy file cấu hình"):
        load_settings(tmp_path / "settings.toml")


def test_file_with_other_encoding_raises_config_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="không phải UTF-8"):
        load_settings(write_settings(tmp_path, VALID_TOML, "utf-16"))
