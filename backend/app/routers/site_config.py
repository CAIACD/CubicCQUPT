# ============================================================
# CubicCQUPT Backend — 站点配置路由
# 管理员设置：首页全景图、备案号等
# ============================================================

import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth_deps import get_admin_user
from app.models.user import User
from app.models.site_config import SiteConfig
from app.services.upload_service import media_exts, save_upload

router = APIRouter()

VALID_KEYS = {"home_panorama", "beian_icp", "beian_police", "beian_police_url", "map_url", "registration_enabled"}


def _get_config_dict(db: Session) -> dict[str, str]:
    """读取所有站点配置，返回 key→value 字典"""
    rows = db.query(SiteConfig).all()
    return {row.key: row.value for row in rows}


def _set_config(db: Session, key: str, value: str):
    """设置/更新单个配置项"""
    row = db.query(SiteConfig).filter(SiteConfig.key == key).first()
    if row:
        row.value = value
    else:
        row = SiteConfig(key=key, value=value)
        db.add(row)
    db.commit()


@router.get("/public")
async def get_public_config(
    db: Session = Depends(get_db),
):
    """公开接口：读取前端需要的配置（全景图、备案号）"""
    cfg = _get_config_dict(db)
    return {
        "home_panorama": cfg.get("home_panorama", ""),
        "beian_icp": cfg.get("beian_icp", ""),
        "beian_police": cfg.get("beian_police", ""),
        "beian_police_url": cfg.get("beian_police_url", ""),
        "map_url": cfg.get("map_url", ""),
        "registration_enabled": cfg.get("registration_enabled", "true"),
    }


@router.get("/admin")
async def get_admin_config(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员读取全部配置"""
    return _get_config_dict(db)


@router.put("/admin")
async def update_admin_config(
    data: dict,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员更新配置（只处理合法 key）"""
    for key, value in data.items():
        if key in VALID_KEYS:
            _set_config(db, key, str(value))
    return _get_config_dict(db)


@router.post("/admin/panorama")
async def upload_panorama(
    # 鉴权依赖前置：先验证管理员身份，再解析请求体
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
    file: UploadFile = File(..., description="全景图，支持 jpg/png/webp"),
):
    """上传首页全景图"""
    _name, url, _size = await save_upload(
        file,
        "uploads/panorama",
        allowed_exts=media_exts("panorama"),
        prefix="pano_",
        max_bytes=30 * 1024 * 1024,
    )

    _set_config(db, "home_panorama", url)
    return {"url": url}
