# ============================================================
# CubicCQUPT Backend — 用户路由
# ============================================================

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies.auth_deps import get_current_user
from app.models.user import User
from app.schemas.user import ChangePasswordRequest, UserOut, UserUpdate
from app.services.auth_service import verify_password
from app.services.upload_service import image_exts, save_upload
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
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改当前登录用户的密码

    安全要求：必须提供旧密码。否则仅凭一个被盗的 Token
    就能直接改密码并长期接管账号。
    """
    if not verify_password(data.old_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码不正确",
        )
    user = update_user_password(db, current_user.id, data.new_password)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return {"message": "密码修改成功"}


@router.post("/avatar", response_model=UserOut)
async def upload_avatar(
    # 鉴权依赖前置：先验证身份，再解析请求体（缓解未认证即可触发的大体量解析）
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    file: UploadFile = File(..., description="头像图片，支持 jpg/png/gif/webp"),
):
    """上传用户头像"""
    _name, avatar_url, _size = await save_upload(
        file,
        "uploads/avatars",
        allowed_exts=image_exts(),
        prefix="avatar_",
        max_bytes=5 * 1024 * 1024,
    )

    # 更新用户头像URL
    current_user.avatar_url = avatar_url
    db.commit()
    db.refresh(current_user)

    return UserOut.model_validate(current_user)
