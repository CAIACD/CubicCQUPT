# ============================================================
# CubicCQUPT Backend — FastAPI 入口
# 注册路由、配置 CORS、挂载中间件
# ============================================================

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import engine, Base
from app.routers import auth, user, admin, media, message, about, site_config
from app.seed import seed_all

# 导入所有模型以确保表创建
from app.models import User, MediaPost, MediaAttachment, Message, AboutContent, PageView, SiteConfig  # noqa

# 创建所有表（仅开发环境使用，生产推荐 Alembic 迁移）
Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期 —— 启动时创建种子数据。

    替代已废弃的 @app.on_event("startup")。
    """
    seed_all()
    yield


app = FastAPI(
    title="CubicCQUPT (方块重邮) API",
    description="Minecraft 服务器地图展示站后端 API",
    version="1.0.0",
    lifespan=lifespan,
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
os.makedirs("uploads/avatars", exist_ok=True)
os.makedirs("uploads/media", exist_ok=True)
os.makedirs("uploads/panorama", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.middleware("http")
async def reject_oversized_urlencoded(request: Request, call_next):
    """缓解 Starlette urlencoded 表单 DoS（CVE-2026-54283）。

    Starlette < 1.3.1 对 application/x-www-form-urlencoded 不执行
    max_fields / max_part_size 限制，超大 urlencoded 请求体可耗尽内存。
    本项目所有写接口都是 JSON，因此直接拒绝 urlencoded 请求体。
    """
    content_type = request.headers.get("content-type", "")
    if content_type.startswith("application/x-www-form-urlencoded"):
        return JSONResponse(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            content={"detail": "不支持 application/x-www-form-urlencoded，请使用 application/json"},
        )
    return await call_next(request)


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
