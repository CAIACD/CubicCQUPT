# ============================================================
# CubicCQUPT Backend — About 页面内容服务
# ============================================================

from typing import Optional

from sqlalchemy.orm import Session

from app.models.about import AboutContent
from app.schemas.about import AboutContentUpdate


def get_about_content(db: Session) -> Optional[AboutContent]:
    """获取关于页面内容（仅一条记录）"""
    content = db.query(AboutContent).order_by(AboutContent.id.asc()).first()
    return content


def create_about_content(db: Session, overview: str = "", credits: str = "") -> AboutContent:
    """创建关于页面内容"""
    content = AboutContent(overview=overview, credits=credits)
    db.add(content)
    db.commit()
    db.refresh(content)
    return content


def update_about_content(db: Session, data: AboutContentUpdate) -> Optional[AboutContent]:
    """更新关于页面内容"""
    content = get_about_content(db)
    if not content:
        # 如果没有记录则创建一条
        return create_about_content(db)

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(content, key, value)

    db.commit()
    db.refresh(content)
    return content


def get_or_create_about_content(db: Session) -> AboutContent:
    """获取或创建关于页面内容"""
    content = get_about_content(db)
    if not content:
        content = create_about_content(db)
    return content
