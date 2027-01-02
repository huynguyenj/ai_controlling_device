"""Test thiết lập log."""

import logging
from collections.abc import Iterator
from pathlib import Path

import pytest

from assistant.core.diagnostics.errors import ConfigError
from assistant.core.diagnostics.log_setup import LOG_FILE_NAME, setup_logging


@pytest.fixture(autouse=True)
def restore_logging() -> Iterator[None]:
    """Trả log về như cũ, để test này không ảnh hưởng test khác và file log được đóng."""
    root_logger = logging.getLogger()
    assistant_logger = logging.getLogger("assistant")
    old_handlers = list(root_logger.handlers)
    old_levels = (root_logger.level, assistant_logger.level)
    yield
    for handler in set(root_logger.handlers) - set(old_handlers):
        root_logger.removeHandler(handler)
        handler.close()
    root_logger.setLevel(old_levels[0])
    assistant_logger.setLevel(old_levels[1])


def read_log(log_folder: Path) -> str:
    return (log_folder / LOG_FILE_NAME).read_text(encoding="utf-8")


def test_log_line_contains_logger_name_and_command_id(tmp_path: Path) -> None:
    setup_logging(tmp_path / "logs", "INFO")

    logging.getLogger("assistant.actions").info("Đã mở Chrome", extra={"command_id": "a1b2"})

    assert "INFO assistant.actions [a1b2] Đã mở Chrome" in read_log(tmp_path / "logs")


def test_log_line_without_command_id_uses_placeholder(tmp_path: Path) -> None:
    setup_logging(tmp_path, "INFO")

    logging.getLogger("assistant.main").info("Đang khởi động")

    assert "[-] Đang khởi động" in read_log(tmp_path)


@pytest.mark.parametrize(("logger_name", "is_written"), [("assistant.stt", True), ("httpx", False)])
def test_debug_level_applies_only_to_assistant(
    tmp_path: Path, logger_name: str, is_written: bool
) -> None:
    setup_logging(tmp_path, "DEBUG")

    logging.getLogger(logger_name).debug("chi tiết")

    assert ("chi tiết" in read_log(tmp_path)) is is_written


def test_unusable_folder_raises_config_error(tmp_path: Path) -> None:
    file_path = tmp_path / "logs"
    file_path.write_text("đây là file, không phải thư mục", encoding="utf-8")

    with pytest.raises(ConfigError, match="Không ghi được log"):
        setup_logging(file_path, "INFO")
