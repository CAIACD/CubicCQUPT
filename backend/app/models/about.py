# ============================================================
# CubicCQUPT Backend — About 页面内容模型
# 概览 + 鸣谢信息（管理员可编辑）
# ============================================================

from datetime import datetime

from sqlalchemy import DateTime, Integer, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AboutContent(Base):
    """关于页面内容模型"""

    __tablename__ = "about_content"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    overview: Mapped[str] = mapped_column(Text, nullable=False, default="", comment="项目概览(HTML)")
    credits: Mapped[str] = mapped_column(Text, nullable=False, default="", comment="鸣谢信息(JSON)")
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False, comment="更新时间")

    def __repr__(self) -> str:
        return f"<AboutContent(id={self.id})>"
