"""Thiết lập nơi ghi và định dạng log cho cả ứng dụng."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from assistant.core.diagnostics.errors import ConfigError

LOG_FILE_NAME = "assistant.log"

# Giữ tối đa khoảng 4 MB log: đủ xem lại vài ngày mà không chiếm ổ đĩa.
MAX_FILE_BYTES = 1_000_000
BACKUP_FILE_COUNT = 3

LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s [%(command_id)s] %(message)s"

# Hiện ở chỗ command_id khi dòng log không thuộc câu lệnh nào, ví dụ lúc khởi động.
NO_COMMAND_ID = "-"


def setup_logging(log_folder: Path, level: str) -> None:
    """Ghi log vào file trong `log_folder`. Chỉ gọi một lần, khi khởi động.

    Dòng log thuộc một câu lệnh thì truyền mã của lệnh đó để lọc theo từng lệnh:
        logger.info("Đã mở ứng dụng", extra={"command_id": command_id})

    Args:
        log_folder: Thư mục chứa log, được tạo nếu chưa có.
        level: Mức log của dự án, ví dụ "INFO".

    Raises:
        ConfigError: Không tạo được thư mục hoặc không ghi được file log.
    """
    try:
        log_folder.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            log_folder / LOG_FILE_NAME,
            maxBytes=MAX_FILE_BYTES,
            backupCount=BACKUP_FILE_COUNT,
            encoding="utf-8",
        )
    except OSError as error:
        raise ConfigError(f"Không ghi được log vào thư mục '{log_folder}': {error}") from error

    file_handler.setFormatter(logging.Formatter(LOG_FORMAT, defaults={"command_id": NO_COMMAND_ID}))
    root_logger = logging.getLogger()
    root_logger.addHandler(file_handler)

    # Thư viện ngoài chỉ được ghi từ mức cảnh báo. Ở mức INFO, httpx ghi cả địa chỉ đang
    # gọi, trong đó có từ khóa tìm web của người dùng.
    root_logger.setLevel(logging.WARNING)
    logging.getLogger("assistant").setLevel(level)
