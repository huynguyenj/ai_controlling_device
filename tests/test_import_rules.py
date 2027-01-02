"""Kiểm tra code import đúng quy tắc trong docs/PROJECT_STRUCTURE.md."""

import ast
from pathlib import Path

import pytest

SOURCE_FOLDER = Path(__file__).parents[1] / "src" / "assistant"

# Hai file nối các chức năng lại với nhau, nên được import từ gốc của mọi chức năng.
ASSEMBLY_FILES = {"main", "pipeline"}


def find_import_violations(source_code: str, owner: str) -> list[str]:
    """Tìm các lệnh import trái quy tắc trong một file.

    Cách làm:
        1. Đọc code thành cây cú pháp, không chạy code đó.
        2. Lấy tên đầy đủ của mọi mô-đun được import, kể cả import bên trong hàm.
        3. Đối chiếu từng tên với quy tắc.

    Ví dụ:
        "import assistant.guard" trong router -> ["assistant.guard"]

    Args:
        source_code: Nội dung file Python.
        owner: Chức năng chứa file, ví dụ "router". File ở gốc thì là tên file, ví dụ "main".

    Returns:
        Tên các mô-đun bị import sai. Rỗng nếu file đúng quy tắc.
    """
    return [
        module_name
        for node in ast.walk(ast.parse(source_code))
        for module_name in _get_imported_modules(node)
        if not _is_import_allowed(module_name, owner)
    ]


@pytest.mark.parametrize(
    "source_path",
    sorted(SOURCE_FOLDER.rglob("*.py")),
    ids=lambda path: path.relative_to(SOURCE_FOLDER).as_posix(),
)
def test_source_file_follows_import_rules(source_path: Path) -> None:
    owner = source_path.relative_to(SOURCE_FOLDER).parts[0].removesuffix(".py")

    violations = find_import_violations(source_path.read_text(encoding="utf-8"), owner)

    assert violations == []


@pytest.mark.parametrize(
    ("owner", "source_code"),
    [
        ("router", "import re"),
        ("router", "from assistant.core.models import Command"),
        ("router", "from assistant.router.matching.app_name_matcher import find_app"),
        ("core", "from assistant.core.diagnostics.errors import AssistantError"),
        ("main", "from assistant.router import CommandRouter"),
        ("main", "from assistant.pipeline import Pipeline"),
        ("pipeline", "from assistant.guard import ActionGuard"),
    ],
)
def test_allowed_import_has_no_violation(owner: str, source_code: str) -> None:
    assert find_import_violations(source_code, owner) == []


@pytest.mark.parametrize(
    ("owner", "source_code"),
    [
        ("router", "from assistant.guard import ActionGuard"),
        ("router", "import assistant.guard"),
        ("router", "from assistant import guard"),
        ("router", "from assistant.pipeline import Pipeline"),
        ("router", "from .matching import find_app"),
        ("router", "def load() -> None:\n    import assistant.guard"),
        ("core", "from assistant.router import CommandRouter"),
        ("main", "from assistant.router.matching import find_app"),
        ("pipeline", "from assistant.main import run"),
    ],
)
def test_forbidden_import_is_reported(owner: str, source_code: str) -> None:
    assert len(find_import_violations(source_code, owner)) == 1


def _get_imported_modules(node: ast.AST) -> list[str]:
    """Lấy tên mô-đun từ một lệnh import. Rỗng nếu không phải lệnh import."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if not isinstance(node, ast.ImportFrom):
        return []
    # Giữ dấu chấm ở đầu để nhận ra import tương đối: "from .matching" -> ".matching".
    module_name = "." * node.level + (node.module or "")
    if module_name == "assistant":
        # "from assistant import guard" thật ra là import assistant.guard.
        return [f"assistant.{alias.name}" for alias in node.names]
    return [module_name]


def _is_import_allowed(module_name: str, owner: str) -> bool:
    if module_name.startswith("."):
        return False
    package_name, *inner_names = module_name.split(".")
    if package_name != "assistant" or not inner_names:
        return True
    target = inner_names[0]
    if target in {owner, "core"}:
        return True
    # Từ đây là import sang phần khác: chỉ file nối được làm, và chỉ từ gốc.
    is_feature_root = len(inner_names) == 1 and target != "main"
    return owner in ASSEMBLY_FILES and is_feature_root
