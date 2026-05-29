# ============================================================
# CubicCQUPT Backend — 关于页面 Pydantic Schema
# ============================================================

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AboutContentOut(BaseModel):
    """关于页面内容输出"""
    id: int
    overview: str
    credits: str
    updated_at: datetime

    class Config:
        from_attributes = True


class CreditEntryOut(BaseModel):
    """鸣谢条目（含头像）"""
    name: str
    role: str
    desc: Optional[str] = None
    avatar_url: Optional[str] = None


class AboutContentOutEnriched(BaseModel):
    """关于页面输出（credits 已解析为数组含头像）"""
    id: int
    overview: str
    credits: list[CreditEntryOut]
    updated_at: datetime


class AboutContentUpdate(BaseModel):
    """关于页面内容更新请求"""
    overview: Optional[str] = Field(None, description="项目概览(HTML)")
    credits: Optional[str] = Field(None, description="鸣谢信息(JSON)")
