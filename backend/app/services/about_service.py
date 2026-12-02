# ============================================================
# CubicCQUPT Backend — About 页面内容服务
# ============================================================

from typing import Optional

from sqlalchemy.orm import Session

from app.models.about import AboutContent
from app.schemas.about import AboutContentUpdate
from app.services.sanitize_service import clean_html


def get_about_content(db: Session) -> Optional[AboutContent]:
    """获取关于页面内容（仅一条记录）"""
    content = db.query(AboutContent).order_by(AboutContent.id.asc()).first()
    return content


def create_about_content(db: Session, overview: str = "", credits: str = "") -> AboutContent:
    """创建关于页面内容（overview 入库前做 HTML 白名单净化）"""
    content = AboutContent(overview=clean_html(overview) or "", credits=credits)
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
        # overview 是会被前端 v-html 渲染的富文本，必须白名单净化
        if key == "overview" and isinstance(value, str):
            value = clean_html(value)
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
