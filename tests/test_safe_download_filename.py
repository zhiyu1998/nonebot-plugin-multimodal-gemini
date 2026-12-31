"""Regression for #16: video download URLs must not become nested paths."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "nonebot-plugin-multimodal-gemini"
SPEC = importlib.util.spec_from_file_location("gemini_safe_filename", ROOT / "safe_filename.py")
assert SPEC is not None and SPEC.loader is not None
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def test_url_with_query_does_not_create_nested_path() -> None:
    url = (
        "https://multimedia.nt.qq.com.cn/download?appid=1415&format=t264"
        "&orgfmt=t265&spec=200300&rkey=CAESoAEc"
    )
    name = mod.build_safe_download_filename("video", url, b"not-a-real-media")
    assert "/" not in name
    assert "\\" not in name
    assert "?" not in name
    assert name.startswith("video_")
    assert name.endswith(".bin")


def test_plain_file_id_keeps_simple_extension() -> None:
    name = mod.build_safe_download_filename("image", "abcd1234.jpg", b"")
    assert name.startswith("image_")
    assert name.endswith(".jpg")


def test_guessed_extension_used_when_name_has_no_safe_suffix() -> None:
    def guess(_content: bytes):
        return "mp4"

    name = mod.build_safe_download_filename(
        "video", "file_without_ext", b"data", guess_extension=guess
    )
    assert name.endswith(".mp4")
