# ============================================================
# CubicCQUPT Backend — Message 数据库模型
# 访客留言
# ============================================================

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Message(Base):
    """留言模型"""

    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, comment="留言者名称")
    email: Mapped[str] = mapped_column(String(200), nullable=True, comment="邮箱")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="留言内容")
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否已读")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")

    def __repr__(self) -> str:
        return f"<Message(id={self.id}, name={self.name})>"
