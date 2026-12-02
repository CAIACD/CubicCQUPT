# ============================================================
# CubicCQUPT Backend — 认证路由
# ============================================================

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.site_config import SiteConfig
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserOut
from app.services.auth_service import (
    authenticate_user,
    create_access_token,
    register_user,
)
from app.dependencies.auth_deps import get_current_user
from app.models.user import User
from app.services.rate_limit_service import enforce, login_limiter, register_limiter

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(req: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    """
    用户注册
    - 限流：每 IP 每小时最多 5 个账号
    - 检查注册开关
    - 创建新用户并返回 JWT Token
    """
    enforce(register_limiter, request, "register")

    # 检查注册功能是否启用
    reg_enabled = db.query(SiteConfig).filter(
        SiteConfig.key == "registration_enabled"
    ).first()
    if reg_enabled and reg_enabled.value == "false":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="注册功能已关闭",
        )

    try:
        user = register_user(db, req)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    access_token = create_access_token(data={"sub": user.id})
    return TokenResponse(access_token=access_token, user=UserOut.model_validate(user))


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """
    用户登录
    - 限流：每 IP 每分钟最多 8 次尝试（防暴力破解）
    - 验证用户名和密码，返回 JWT Token
    """
    enforce(login_limiter, request, "login")

    try:
        user = authenticate_user(db, req)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

    access_token = create_access_token(data={"sub": user.id})
    return TokenResponse(access_token=access_token, user=UserOut.model_validate(user))


@router.post("/refresh")
async def refresh_token(current_user: User = Depends(get_current_user)):
    """
    刷新 Token
    - 需要有效的 Token
    - 返回新的 JWT Token
    """
    access_token = create_access_token(data={"sub": current_user.id})
    return {"access_token": access_token, "token_type": "bearer"}
