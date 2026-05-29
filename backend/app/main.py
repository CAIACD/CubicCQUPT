# ============================================================
# CubicCQUPT Backend — FastAPI 入口
# 注册路由、配置 CORS、挂载中间件
# ============================================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine, Base
from app.routers import auth, user, admin, media, message, about, site_config
from app.seed import seed_all

# 导入所有模型以确保表创建
from app.models import User, MediaPost, MediaAttachment, Message, AboutContent, PageView, SiteConfig  # noqa

# 创建所有表（仅开发环境使用，生产推荐 Alembic 迁移）
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CubicCQUPT (方块重邮) API",
    description="Minecraft 服务器地图展示站后端 API",
    version="1.0.0",
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "https://cquptmc.cyou",
        "https://www.cquptmc.cyou",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录（头像、媒体上传）
import os
os.makedirs("uploads/avatars", exist_ok=True)
os.makedirs("uploads/media", exist_ok=True)
os.makedirs("uploads/panorama", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# 应用启动时创建默认管理员
@app.on_event("startup")
async def on_startup():
    seed_all()

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(user.router, prefix="/api/v1/user", tags=["用户"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["管理员"])
app.include_router(media.router, prefix="/api/v1/media", tags=["媒体展示"])
app.include_router(message.router, prefix="/api/v1/message", tags=["留言提交"])
app.include_router(about.router, prefix="/api/v1/about", tags=["关于页面"])
app.include_router(site_config.router, prefix="/api/v1/site", tags=["站点配置"])


@app.get("/api/health", tags=["健康检查"])
async def health_check():
    """健康检查端点"""
    return {"status": "ok", "service": "CubicCQUPT Backend"}
