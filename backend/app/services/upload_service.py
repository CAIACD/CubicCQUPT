# ============================================================
# CubicCQUPT Backend — 上传安全服务
# 扩展名白名单 + 魔数校验 + 大小限制 + 图片重编码（剥离 EXIF）
# ============================================================

from __future__ import annotations

import io
import os
import uuid
from typing import Optional

from fastapi import HTTPException, UploadFile, status

# 魔数（文件头）→ 允许的扩展名集合
_MAGIC_SIGNATURES: list[tuple[bytes, set[str]]] = [
    (b"\xff\xd8\xff", {".jpg", ".jpeg"}),
    (b"\x89PNG\r\n\x1a\n", {".png"}),
    (b"GIF87a", {".gif"}),
    (b"GIF89a", {".gif"}),
    (b"RIFF", {".webp"}),  # 需进一步确认 WEBP 标记
]

# 视频容器魔数（仅 admin 媒体上传允许）
_VIDEO_SIGNATURES: list[tuple[bytes, set[str]]] = [
    (b"\x1a\x45\xdf\xa3", {".webm", ".mkv"}),          # EBML / Matroska
    (b"OggS", {".ogv"}),
]

_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
_VIDEO_EXTS = {".mp4", ".webm", ".mkv", ".ogv", ".mov"}

# 默认单文件上限
DEFAULT_MAX_BYTES = 50 * 1024 * 1024


def _sniff(head: bytes, ext: str) -> bool:
    """校验文件头是否与声明的扩展名匹配"""
    if ext == ".webp":
        return head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    if ext == ".mp4" or ext == ".mov":
        # ftyp box 位于第 4..8 字节
        return len(head) >= 12 and head[4:8] == b"ftyp"
    for sig, exts in _MAGIC_SIGNATURES + _VIDEO_SIGNATURES:
        if ext in exts and head.startswith(sig):
            return True
    return False


def _safe_ext(filename: Optional[str], allowed: set[str]) -> str:
    """从原始文件名取出扩展名并做白名单校验"""
    ext = os.path.splitext(filename or "")[1].lower()
    if not ext:
        # 无扩展名 → 按未知类型拒绝
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="文件缺少扩展名",
        )
    if ext not in allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件格式 {ext}，允许: {', '.join(sorted(allowed))}",
        )
    return ext


async def save_upload(
    file: UploadFile,
    dest_dir: str,
    *,
    allowed_exts: set[str],
    prefix: str = "",
    max_bytes: int = DEFAULT_MAX_BYTES,
    reencode_image: bool = True,
) -> tuple[str, str, int]:
    """安全保存上传文件。

    返回 (文件名, 相对 URL 路径, 字节数)。

    防护点：
      1. 扩展名白名单（不是黑名单）
      2. 魔数校验，拒绝「改名伪装」的 HTML/SVG/脚本
      3. 大小上限，避免磁盘打满
      4. 文件名完全由 uuid 生成，不信任用户提供的路径（防目录穿越）
      5. 图片用 Pillow 重新编码，剥离 EXIF（GPS/设备信息）并消除多格式歧义
    """
    ext = _safe_ext(file.filename, allowed_exts)

    content = await file.read()
    size = len(content)

    if size == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="空文件")
    if size > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"文件过大（{size} 字节），上限 {max_bytes} 字节",
        )

    head = content[:32]
    if not _sniff(head, ext):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"文件内容与扩展名 {ext} 不符，已拒绝",
        )

    # 图片重编码：统一为安全的位图，剥离元数据
    if reencode_image and ext in _IMAGE_EXTS:
        try:
            from PIL import Image

            with Image.open(io.BytesIO(content)) as im:
                im.load()
                fmt = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG",
                       ".gif": "GIF", ".webp": "WEBP"}[ext]
                out = io.BytesIO()
                if fmt == "JPEG" and im.mode not in ("RGB", "L"):
                    im = im.convert("RGB")
                save_kwargs = {"format": fmt}
                if fmt == "JPEG":
                    save_kwargs.update(quality=88, optimize=True)
                im.save(out, **save_kwargs)
                content = out.getvalue()
                size = len(content)
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="图片解析失败，文件可能已损坏或不是真正的图片",
            )

    unique_name = f"{prefix}{uuid.uuid4().hex}{ext}"
    os.makedirs(dest_dir, exist_ok=True)
    save_path = os.path.join(dest_dir, unique_name)

    # 二次确认落盘路径仍在目标目录内（防目录穿越）
    real_dir = os.path.realpath(dest_dir)
    real_path = os.path.realpath(save_path)
    if os.path.dirname(real_path) != real_dir:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="非法的文件路径",
        )

    with open(real_path, "wb") as f:
        f.write(content)

    return unique_name, f"/uploads/{os.path.basename(real_dir)}/{unique_name}", size


def image_exts() -> set[str]:
    return set(_IMAGE_EXTS)


def media_exts(file_type: str) -> set[str]:
    """按媒体类型返回允许的扩展名集合"""
    if file_type == "image":
        return set(_IMAGE_EXTS)
    if file_type == "video":
        return set(_VIDEO_EXTS)
    if file_type == "panorama":
        return {".jpg", ".jpeg", ".png", ".webp"}
    return set(_IMAGE_EXTS)
