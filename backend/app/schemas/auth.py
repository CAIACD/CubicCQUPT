# ============================================================
# CubicCQUPT Backend — 认证相关 Pydantic Schema
# ============================================================

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    """注册请求"""
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    password: str = Field(..., min_length=6, max_length=128, description="密码")


class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class TokenResponse(BaseModel):
    """Token 响应"""
    access_token: str = Field(..., description="JWT Token")
    token_type: str = Field("bearer", description="Token 类型")
    user: "UserOut" = Field(..., description="用户信息")


class RefreshResponse(BaseModel):
    """Token 刷新响应"""
    access_token: str = Field(..., description="新 JWT Token")
    token_type: str = Field("bearer", description="Token 类型")


# 避免循环导入
from app.schemas.user import UserOut  # noqa: E402, F401
TokenResponse.model_rebuild()
