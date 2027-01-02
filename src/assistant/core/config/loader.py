"""Đọc file cấu hình TOML và báo lỗi để người dùng tự sửa được."""

import re
import tomllib
from pathlib import Path

from pydantic import ValidationError
from pydantic_core import ErrorDetails

from assistant.core.config.schemas import AppSettings
from assistant.core.diagnostics.errors import ConfigError

# Khớp "[user]", "[ user ] # ghi chú". Không khớp "name = 1".
TABLE_HEADER = re.compile(r"\s*\[\s*([^\[\]]+?)\s*\]")

# Khớp 'name = "Huy"'. Không khớp '# name = "Huy"'.
KEY_ASSIGNMENT = re.compile(r"""\s*["']?([\w-]+)["']?\s*=""")

# Loại lỗi của pydantic -> câu giải thích cho người dùng.
REASON_BY_ERROR_TYPE = {
    "missing": "thiếu mục này",
    "extra_forbidden": "không có mục nào tên như vậy, hãy kiểm tra chính tả",
    "string_type": "phải là chữ đặt trong dấu ngoặc kép",
    "path_type": "phải là đường dẫn đặt trong dấu ngoặc kép",
    "string_too_short": "không được để trống",
    "model_type": "phải là một nhóm, viết tên trong dấu ngoặc vuông",
}


def load_settings(settings_path: Path) -> AppSettings:
    """Đọc và kiểm tra file cấu hình.

    Raises:
        ConfigError: Không đọc được file, sai cú pháp, hoặc có giá trị không hợp lệ.
            Nội dung nêu số dòng và giá trị sai của mọi chỗ cần sửa.
    """
    toml_text = _read_text(settings_path)
    try:
        return AppSettings.model_validate(tomllib.loads(toml_text))
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"File cấu hình '{settings_path}' sai cú pháp: {error}") from error
    except ValidationError as error:
        problems = [_describe_problem(detail, toml_text) for detail in error.errors()]
        raise ConfigError(
            f"File cấu hình '{settings_path}' có {len(problems)} chỗ sai:\n" + "\n".join(problems)
        ) from error


def _read_text(settings_path: Path) -> str:
    try:
        # utf-8-sig đọc được cả file có ký tự BOM ở đầu, do một số trình soạn thảo thêm vào.
        return settings_path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as error:
        raise ConfigError(f"Không tìm thấy file cấu hình '{settings_path}'") from error
    except UnicodeDecodeError as error:
        raise ConfigError(
            f"File cấu hình '{settings_path}' không phải UTF-8, hãy lưu lại bằng UTF-8"
        ) from error
    except OSError as error:
        raise ConfigError(f"Không mở được file cấu hình '{settings_path}': {error}") from error


def _describe_problem(detail: ErrorDetails, toml_text: str) -> str:
    """Viết một lỗi của pydantic thành một dòng, ví dụ:

    - Dòng 4, mục 'user.name': không được để trống (đang ghi: '')
    """
    names = [str(part) for part in detail["loc"]]
    line_number = _find_line_number(names, toml_text)
    position = f"Dòng {line_number}, mục" if line_number else "Mục"

    if detail["type"] == "enum":
        reason = f"phải là một trong {detail['ctx']['expected'].replace(' or ', ', ')}"
    else:
        reason = REASON_BY_ERROR_TYPE.get(detail["type"], detail["msg"])

    # Mục bị thiếu thì không có giá trị sai để hiện.
    value = "" if detail["type"] == "missing" else f" (đang ghi: {detail['input']!r})"
    return f"- {position} '{'.'.join(names)}': {reason}{value}"


def _find_line_number(names: list[str], toml_text: str) -> int | None:
    """Tìm dòng chứa một mục trong file TOML.

    Vấn đề:
        tomllib chỉ trả về giá trị, không cho biết giá trị đó nằm ở dòng nào.

    Cách làm:
        Đọc từng dòng, nhớ đang ở trong nhóm "[...]" nào, rồi so tên nhóm và tên mục.

    Ví dụ:
        ["user", "name"] với "[user]\\nname = 1" -> 2

    Returns:
        Số dòng, tính từ 1. Nếu mục bị thiếu thì là dòng mở đầu nhóm chứa nó. None nếu
        không tìm thấy, khi đó thông báo chỉ nêu tên mục.
    """
    *table_names, key_name = names
    table_name = ".".join(table_names)
    current_table = ""
    table_line = None

    for line_number, line in enumerate(toml_text.splitlines(), start=1):
        if header := TABLE_HEADER.match(line):
            current_table = header[1]
            if current_table == ".".join(names):
                return line_number
            if current_table == table_name:
                table_line = line_number
            continue
        assignment = KEY_ASSIGNMENT.match(line)
        if assignment and current_table == table_name and assignment[1] == key_name:
            return line_number
    return table_line
