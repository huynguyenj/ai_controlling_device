"""Các lớp lỗi của dự án."""


class AssistantError(Exception):
    """Lớp gốc của mọi lỗi do dự án tự ném ra.

    Nhờ có lớp gốc chung, `main.py` và `pipeline.py` phân biệt được lỗi đã lường trước
    với lỗi lập trình.
    """


class ConfigError(AssistantError):
    """Cấu hình thiếu hoặc sai. Nội dung lỗi viết cho người dùng đọc và tự sửa được."""


class AudioDeviceError(AssistantError):
    """Ko dùng được micro hoặc loa"""
