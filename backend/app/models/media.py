# ============================================================
# CubicCQUPT Backend — Media 数据库模型
# 媒体文章与附件
# ============================================================

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

import enum


class FileType(str, enum.Enum):
    """文件类型枚举"""
    image = "image"
    video = "video"
    panorama = "panorama"


class MediaPost(Base):
    """媒体文章模型"""

    __tablename__ = "media_posts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False, comment="标题")
    content: Mapped[str] = mapped_column(Text, nullable=True, comment="富文本内容(HTML)")
    cover_url: Mapped[str] = mapped_column(String(500), nullable=True, comment="封面图URL")
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否发布")
    view_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="浏览量")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False, comment="更新时间")

    # 关联附件
    attachments: Mapped[list["MediaAttachment"]] = relationship(
        "MediaAttachment", back_populates="media_post",
        cascade="all, delete-orphan", order_by="MediaAttachment.sort_order"
    )

    def __repr__(self) -> str:
        return f"<MediaPost(id={self.id}, title={self.title})>"


class MediaAttachment(Base):
    """媒体附件模型"""

    __tablename__ = "media_attachments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    media_post_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("media_posts.id", ondelete="CASCADE"),
        nullable=False, comment="所属文章ID"
    )
    file_type: Mapped[FileType] = mapped_column(
        Enum(FileType), nullable=False, comment="文件类型"
    )
    file_url: Mapped[str] = mapped_column(String(500), nullable=False, comment="文件URL")
    original_name: Mapped[str] = mapped_column(String(255), nullable=True, comment="原始文件名")
    file_size: Mapped[int] = mapped_column(Integer, nullable=True, comment="文件大小(字节)")
    embed_token: Mapped[str] = mapped_column(String(64), nullable=True, comment="嵌入标记")
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="排序序号")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False, comment="创建时间")

    # 关联文章
    media_post: Mapped["MediaPost"] = relationship("MediaPost", back_populates="attachments")

    def __repr__(self) -> str:
        return f"<MediaAttachment(id={self.id}, type={self.file_type})>"
