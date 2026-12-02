# ============================================================
# CubicCQUPT Backend — 用户相关 Pydantic Schema
# ============================================================

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.password_policy import MIN_PASSWORD_LENGTH, validate_password_strength


class UserCreate(BaseModel):
    """管理员创建用户请求"""
    username: str = Field(..., min_length=2, max_length=50, description="用户名")
    email: EmailStr = Field(..., description="邮箱")
    password: str = Field(..., min_length=MIN_PASSWORD_LENGTH, max_length=128, description="密码（至少 8 位）")
    role: str = Field("user", description="角色")
    is_active: bool = Field(True, description="是否激活")

    @field_validator("password")
    @classmethod
    def _check_password(cls, v: str) -> str:
        return validate_password_strength(v)


class UserOut(BaseModel):
    """用户信息输出"""
    id: int
    username: str
    email: str
    avatar_url: Optional[str] = None
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    """用户信息更新请求"""
    username: Optional[str] = Field(None, min_length=2, max_length=50)
    email: Optional[EmailStr] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class UserList(BaseModel):
    """用户列表（管理员用）"""
    total: int
    items: list[UserOut]
    page: int
    page_size: int


class ChangePasswordRequest(BaseModel):
    """修改密码请求（必须提供旧密码）"""
    old_password: str = Field(..., min_length=1, description="当前密码")
    new_password: str = Field(
        ..., min_length=MIN_PASSWORD_LENGTH, max_length=128, description="新密码（至少 8 位）"
    )

    @field_validator("new_password")
    @classmethod
    def _check_password(cls, v: str) -> str:
        return validate_password_strength(v)
