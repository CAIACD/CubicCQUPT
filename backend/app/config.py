# ============================================================
# CubicCQUPT Backend — 配置管理
# ============================================================

from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类，从 .env 文件 / 环境变量加载"""

    # JWT 配置
    # 安全要求：SECRET_KEY 不允许有默认值，必须由部署者显式提供。
    # 历史版本曾有 "your-secret-key-change-in-production" 默认值，
    # 一旦忘记覆盖会导致所有 JWT 可被伪造，故已移除。
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 小时

    # 数据库
    DATABASE_URL: str = "sqlite:///./data/cubiccq.db"

    # 服务器
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    FRONTEND_URL: str = "http://localhost:5173"

    @field_validator("SECRET_KEY")
    @classmethod
    def _check_secret_key(cls, v: str) -> str:
        """密钥强度校验 —— 防止空密钥 / 占位符密钥上线。

        空或过短的 HMAC 密钥会导致 JWT 可被伪造（参见 CVE-2026-120459
        一类「零长度密钥」问题），因此在启动阶段就拒绝。
        """
        if not v or not v.strip():
            raise ValueError(
                "SECRET_KEY 不能为空。请生成随机值后写入 .env，例如: "
                "openssl rand -hex 32"
            )
        if v.strip() == "your-secret-key-change-in-production":
            raise ValueError(
                "SECRET_KEY 仍是示例占位符，必须替换为随机值。例如: "
                "openssl rand -hex 32"
            )
        if len(v.strip()) < 32:
            raise ValueError(
                f"SECRET_KEY 过短（当前 {len(v.strip())} 字符，要求 >= 32）。例如: "
                "openssl rand -hex 32"
            )
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 全局单例
settings = Settings()
