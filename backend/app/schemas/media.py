# ============================================================
# CubicCQUPT Backend — 媒体相关 Pydantic Schema
# ============================================================

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class MediaAttachmentOut(BaseModel):
    """媒体附件输出"""
    id: int
    media_post_id: int
    file_type: str
    file_url: str
    original_name: Optional[str] = None
    file_size: Optional[int] = None
    embed_token: Optional[str] = None
    sort_order: int
    created_at: datetime

    class Config:
        from_attributes = True


class MediaPostCreate(BaseModel):
    """媒体文章创建请求"""
    title: str = Field(..., min_length=1, max_length=200, description="标题")
    content: Optional[str] = Field(None, description="富文本内容")
    cover_url: Optional[str] = Field(None, description="封面图URL")
    is_published: bool = Field(False, description="是否发布")


class MediaPostUpdate(BaseModel):
    """媒体文章更新请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = None
    cover_url: Optional[str] = None
    is_published: Optional[bool] = None


class MediaPostOut(BaseModel):
    """媒体文章输出（含附件）"""
    id: int
    title: str
    content: Optional[str] = None
    cover_url: Optional[str] = None
    is_published: bool
    view_count: int = 0
    created_at: datetime
    updated_at: datetime
    attachments: list[MediaAttachmentOut] = []

    class Config:
        from_attributes = True


class MediaPostList(BaseModel):
    """媒体文章列表"""
    total: int
    items: list[MediaPostOut]
    page: int
    page_size: int
