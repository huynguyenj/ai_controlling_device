"""Kiểm tra các file trong config/ đúng cú pháp TOML."""

import tomllib
from pathlib import Path

import pytest

CONFIG_FOLDER = Path(__file__).parents[1] / "config"


@pytest.mark.parametrize("config_path", sorted(CONFIG_FOLDER.glob("*.toml")))
def test_config_file_is_valid_toml(config_path: Path) -> None:
    assert tomllib.loads(config_path.read_text(encoding="utf-8"))
