"""Safe local filenames for downloaded media."""

from __future__ import annotations

import hashlib
import re
from typing import Callable, Optional


def build_safe_download_filename(
    file_type: str,
    file_name: str,
    content: bytes,
    guess_extension: Optional[Callable[[bytes], Optional[str]]] = None,
) -> str:
    """为下载内容构造不会跨目录的本地文件名。

    视频 URL 常带 query。旧逻辑用 rsplit('.', 1) 取扩展名，会把
    cn/download?appid=1 整段当成扩展名，进而在 Windows 上写成跨目录路径。
    """
    digest = hashlib.sha1(file_name.encode("utf-8", errors="ignore")).hexdigest()[:12]
    looks_like_url = (
        "://" in file_name
        or "?" in file_name
        or "/" in file_name
        or "\\" in file_name
    )
    ext = None
    if not looks_like_url:
        match = re.fullmatch(
            r"(?P<stem>[A-Za-z0-9._-]{1,128})\.(?P<ext>[A-Za-z0-9]{1,8})",
            file_name,
        )
        if match:
            ext = match.group("ext").lower()
    if not ext:
        if guess_extension is not None:
            guessed = guess_extension(content)
            if guessed:
                ext = str(guessed).lstrip(".").lower()
        if not ext:
            ext = "bin"
    ext = re.sub(r"[^a-z0-9]", "", ext)[:8] or "bin"
    safe_type = re.sub(r"[^A-Za-z0-9_-]", "_", file_type)[:32] or "file"
    return f"{safe_type}_{digest}.{ext}"
