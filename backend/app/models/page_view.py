# ============================================================
# CubicCQUPT Backend — PageView 模型（IP 去重浏览量统计）
# ============================================================

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PageView(Base):
    """页面访问记录（用于 IP 去重浏览量统计）"""

    __tablename__ = "page_views"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    post_id: Mapped[int] = mapped_column(Integer, ForeignKey("media_posts.id", ondelete="CASCADE"), nullable=False, comment="文章ID")
    ip: Mapped[str] = mapped_column(String(64), nullable=False, comment="访客IP")
    view_date: Mapped[date] = mapped_column(Date, nullable=False, comment="访问日期")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False, comment="记录时间")

    def __repr__(self) -> str:
        return f"<PageView(post={self.post_id}, ip={self.ip}, date={self.view_date})>"
