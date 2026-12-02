# ============================================================
# CubicCQUPT Backend — 认证服务
# ============================================================

from datetime import datetime, timedelta, timezone

import jwt
from jwt import PyJWTError as JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest

# 密码哈希上下文 — 使用 bcrypt 算法
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """对密码进行 bcrypt 哈希"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证明文密码与哈希是否匹配"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """签发 JWT Token — 确保 sub 为字符串（JWT 规范要求）"""
    to_encode = data.copy()
    # JWT 规范要求 sub 必须为字符串
    if "sub" in to_encode and not isinstance(to_encode["sub"], str):
        to_encode["sub"] = str(to_encode["sub"])
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def register_user(db: Session, req: RegisterRequest) -> User:
    """用户注册逻辑"""
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == req.username).first():
        raise ValueError("用户名已被占用")

    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == req.email).first():
        raise ValueError("邮箱已被注册")

    # 创建新用户
    user = User(
        username=req.username,
        email=req.email,
        hashed_password=hash_password(req.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, req: LoginRequest) -> User:
    """用户登录认证逻辑"""
    user = db.query(User).filter(User.username == req.username).first()
    if not user:
        raise ValueError("用户名或密码错误")

    if not verify_password(req.password, user.hashed_password):
        raise ValueError("用户名或密码错误")

    if not user.is_active:
        raise ValueError("账号已被禁用")

    return user


def decode_token(token: str) -> dict:
    """解码 JWT Token，返回 payload

    安全说明：
    - 显式校验 SECRET_KEY 非空且足够长，拒绝「零长度 HMAC 密钥」导致的
      JWT 伪造（cryptography 后端在空密钥下会接受任意签名）。
    - 显式限定算法白名单，不接受 "none" 或与密钥类型不匹配的算法。
    """
    key = (settings.SECRET_KEY or "").strip()
    if len(key) < 32:
        raise ValueError("SECRET_KEY 未配置或过短，拒绝签发/校验 Token")

    try:
        payload = jwt.decode(
            token,
            key,
            algorithms=[settings.ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        return payload
    except JWTError:
        raise ValueError("无效的 Token")
