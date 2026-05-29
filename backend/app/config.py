# ============================================================
# CubicCQUPT Backend — 配置管理
# ============================================================

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类，从 .env 文件 / 环境变量加载"""

    # JWT 配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 小时

    # 数据库
    DATABASE_URL: str = "sqlite:///./data/cubiccq.db"

    # 服务器
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    FRONTEND_URL: str = "http://localhost:5173"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 全局单例
settings = Settings()
