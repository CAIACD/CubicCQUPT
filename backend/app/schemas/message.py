# ============================================================
# CubicCQUPT Backend — 留言相关 Pydantic Schema
# ============================================================

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class MessageCreate(BaseModel):
    """留言创建请求"""
    name: str = Field(..., min_length=1, max_length=100, description="留言者名称")
    email: Optional[str] = Field(None, max_length=200, description="邮箱")
    content: str = Field(..., min_length=1, max_length=5000, description="留言内容")


class MessageOut(BaseModel):
    """留言输出"""
    id: int
    name: str
    email: Optional[str] = None
    content: str
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MessageList(BaseModel):
    """留言列表"""
    total: int
    items: list[MessageOut]
    page: int
    page_size: int
