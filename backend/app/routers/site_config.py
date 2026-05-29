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
    file: UploadFile = File(...),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """上传首页全景图"""
    allowed = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
    ext = os.path.splitext(file.filename or "unknown")[1].lower()
    if ext not in allowed:
        raise HTTPException(status_code=400, detail="不支持的文件格式")

    name = f"pano_{uuid.uuid4().hex}{ext}"
    path = os.path.join("uploads/panorama", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    content = await file.read()
    with open(path, "wb") as f:
        f.write(content)

    url = f"/uploads/panorama/{name}"
    _set_config(db, "home_panorama", url)
    return {"url": url}
