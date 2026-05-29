# ============================================================
# CubicCQUPT Backend — 用户路由
# ============================================================

import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth_deps import get_current_user
from app.models.user import User
from app.schemas.user import UserOut, UserUpdate
from app.services.user_service import update_user, update_user_password

router = APIRouter()


@router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户的个人信息"""
    return UserOut.model_validate(current_user)


@router.put("/me", response_model=UserOut)
async def update_me(
    updates: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新当前登录用户的个人信息"""
    user = update_user(db, current_user.id, updates)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return UserOut.model_validate(user)


@router.put("/password")
async def change_password(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改当前登录用户的密码"""
    new_password = data.get("new_password")
    if not new_password or len(new_password) < 6:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="密码长度至少6位")
    user = update_user_password(db, current_user.id, new_password)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return {"message": "密码修改成功"}


@router.post("/avatar", response_model=UserOut)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """上传用户头像"""
    # 校验文件类型
    allowed_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
    ext = os.path.splitext(file.filename or "unknown")[1].lower() if file.filename else ".bin"
    if ext not in allowed_extensions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不支持的文件格式，请上传jpg/png/gif/webp")

    # 生成唯一文件名
    unique_name = f"avatar_{uuid.uuid4().hex}{ext}"
    save_path = os.path.join("uploads/avatars", unique_name)

    # 保存文件
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    # 更新用户头像URL
    avatar_url = f"/uploads/avatars/{unique_name}"
    current_user.avatar_url = avatar_url
    db.commit()
    db.refresh(current_user)

    return UserOut.model_validate(current_user)
