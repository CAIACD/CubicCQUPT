# ============================================================
# CubicCQUPT Backend — 关于页面路由
# 公开查看 + 管理员编辑
# ============================================================

import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth_deps import get_admin_user
from app.models.user import User
from app.schemas.about import AboutContentOut, AboutContentOutEnriched, AboutContentUpdate
from app.services.about_service import get_or_create_about_content, update_about_content

router = APIRouter()


def _enrich_credits(db: Session, credits_json: str) -> list[dict]:
    """将 credits JSON 按用户名匹配用户头像，返回含 avatar_url 的数组"""
    try:
        raw = json.loads(credits_json) if credits_json else []
    except json.JSONDecodeError:
        raw = []
    enriched = []
    for entry in raw:
        name = entry.get("name", "")
        user = db.query(User).filter(User.username == name).first()
        enriched.append({
            "name": name,
            "role": entry.get("role", ""),
            "desc": entry.get("desc"),
            "avatar_url": user.avatar_url if user else None,
        })
    return enriched


@router.get("/public", response_model=AboutContentOutEnriched)
async def get_about_page(
    db: Session = Depends(get_db),
):
    """公开接口：获取关于页面内容（含头像匹配）"""
    content = get_or_create_about_content(db)
    enriched_credits = _enrich_credits(db, content.credits)
    return AboutContentOutEnriched(
        id=content.id,
        overview=content.overview,
        credits=enriched_credits,
        updated_at=content.updated_at,
    )


@router.get("/admin", response_model=AboutContentOutEnriched)
async def admin_get_about(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员获取关于页面内容（编辑用，含头像匹配）"""
    content = get_or_create_about_content(db)
    enriched_credits = _enrich_credits(db, content.credits)
    return AboutContentOutEnriched(
        id=content.id,
        overview=content.overview,
        credits=enriched_credits,
        updated_at=content.updated_at,
    )


@router.put("/admin", response_model=AboutContentOutEnriched)
async def admin_update_about(
    data: AboutContentUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员更新关于页面内容"""
    # 如果 credits 中含有 avatar_url，保存前剥离
    if data.credits:
        try:
            raw = json.loads(data.credits)
            cleaned = [{k: v for k, v in e.items() if k != "avatar_url"} for e in raw]
            data.credits = json.dumps(cleaned)
        except json.JSONDecodeError:
            pass

    content = update_about_content(db, data)
    if not content:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="更新失败")

    enriched_credits = _enrich_credits(db, content.credits)
    return AboutContentOutEnriched(
        id=content.id,
        overview=content.overview,
        credits=enriched_credits,
        updated_at=content.updated_at,
    )
