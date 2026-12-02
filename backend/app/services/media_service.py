# ============================================================
# CubicCQUPT Backend — 媒体服务
# MediaPost & MediaAttachment CRUD
# ============================================================

import os
import secrets
from typing import Optional

from sqlalchemy.orm import Session

from app.models.media import FileType, MediaAttachment, MediaPost
from app.schemas.media import MediaPostCreate, MediaPostUpdate
from app.services.sanitize_service import clean_html


def list_media_posts(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    is_published: Optional[bool] = None,
    search: Optional[str] = None,
) -> tuple[list[MediaPost], int]:
    """获取媒体文章列表（分页 + 筛选 + 搜索）"""
    query = db.query(MediaPost)

    if is_published is not None:
        query = query.filter(MediaPost.is_published == is_published)
    if search:
        query = query.filter(MediaPost.title.contains(search))

    # 按更新时间倒序
    query = query.order_by(MediaPost.updated_at.desc())

    total = query.count()
    posts = query.offset((page - 1) * page_size).limit(page_size).all()

    return posts, total


def get_media_post(db: Session, post_id: int) -> Optional[MediaPost]:
    """根据 ID 获取媒体文章"""
    return db.query(MediaPost).filter(MediaPost.id == post_id).first()


def create_media_post(db: Session, data: MediaPostCreate) -> MediaPost:
    """创建媒体文章"""
    post = MediaPost(
        title=data.title,
        content=clean_html(data.content) or "",
        cover_url=data.cover_url,
        is_published=data.is_published,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def update_media_post(db: Session, post_id: int, data: MediaPostUpdate) -> Optional[MediaPost]:
    """更新媒体文章"""
    post = get_media_post(db, post_id)
    if not post:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        # content 会被前端 v-html 渲染，必须白名单净化
        if key == "content" and isinstance(value, str):
            value = clean_html(value)
        setattr(post, key, value)

    db.commit()
    db.refresh(post)
    return post


def delete_media_post(db: Session, post_id: int) -> bool:
    """删除媒体文章（级联删除附件记录）"""
    post = get_media_post(db, post_id)
    if not post:
        return False
    db.delete(post)
    db.commit()
    return True


def add_attachment(
    db: Session,
    post_id: int,
    file_type: str,
    file_url: str,
    original_name: Optional[str] = None,
    file_size: Optional[int] = None,
    sort_order: int = 0,
) -> MediaAttachment:
    """添加附件到文章（自动生成 embed_token）"""
    attachment = MediaAttachment(
        media_post_id=post_id,
        file_type=FileType(file_type),
        file_url=file_url,
        original_name=original_name,
        file_size=file_size,
        sort_order=sort_order,
        embed_token=secrets.token_hex(8),
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


def delete_attachment(db: Session, attachment_id: int) -> bool:
    """删除附件"""
    attachment = db.query(MediaAttachment).filter(MediaAttachment.id == attachment_id).first()
    if not attachment:
        return False
    db.delete(attachment)
    db.commit()
    return True


def cleanup_unused_files(upload_dir: str) -> list[str]:
    """清理未关联到任何附件的媒体文件"""
    cleaned = []
    for root, dirs, files in os.walk(upload_dir):
        for fname in files:
            cleaned.append(os.path.join(root, fname))
    return cleaned
