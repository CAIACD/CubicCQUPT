# ============================================================
# CubicCQUPT Backend — 留言服务
# Message CRUD + 标记已读
# ============================================================

from typing import Optional

from sqlalchemy.orm import Session

from app.models.message import Message
from app.services.sanitize_service import clean_plain
from app.schemas.message import MessageCreate


def list_messages(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    is_read: Optional[bool] = None,
) -> tuple[list[Message], int]:
    """获取留言列表（分页 + 筛选）"""
    query = db.query(Message)

    if is_read is not None:
        query = query.filter(Message.is_read == is_read)

    # 按创建时间倒序
    query = query.order_by(Message.created_at.desc())

    total = query.count()
    messages = query.offset((page - 1) * page_size).limit(page_size).all()

    return messages, total


def create_message(db: Session, data: MessageCreate) -> Message:
    """创建留言（公开接口，全部字段按纯文本处理，剥离任何 HTML）"""
    message = Message(
        name=clean_plain(data.name) or "",
        email=data.email,
        content=clean_plain(data.content) or "",
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def mark_message_read(db: Session, message_id: int) -> Optional[Message]:
    """标记留言为已读"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        return None
    message.is_read = True
    db.commit()
    db.refresh(message)
    return message


def delete_message(db: Session, message_id: int) -> bool:
    """删除留言"""
    message = db.query(Message).filter(Message.id == message_id).first()
    if not message:
        return False
    db.delete(message)
    db.commit()
    return True
