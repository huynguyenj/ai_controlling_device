"""Các mục được phép có trong config/settings.toml và giá trị hợp lệ của chúng."""

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class LogLevel(StrEnum):
    """Mức log, từ chi tiết nhất tới ít nhất."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"


class _Settings(BaseModel):
    # forbid: gõ sai tên mục thì báo lỗi, thay vì âm thầm dùng giá trị mặc định.
    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)


class UserSettings(_Settings):
    name: str = Field(min_length=1)


class AudioSettings(_Settings):
    # Một phần của tên micro. Chuỗi rỗng nghĩa là dùng micro mặc định của Windows.
    microphone: str


class LogSettings(_Settings):
    level: LogLevel
    # Đường dẫn tương đối được tính từ thư mục gốc của ứng dụng.
    folder: Path


class AppSettings(_Settings):
    """Toàn bộ nội dung của config/settings.toml."""

    user: UserSettings
    log: LogSettings
    audio: AudioSettings
