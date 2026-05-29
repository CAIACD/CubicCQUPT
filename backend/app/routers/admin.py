# ============================================================
# CubicCQUPT Backend — 管理员路由
# ============================================================

import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.dependencies.auth_deps import get_admin_user
from app.models.user import User
from app.models.media import MediaPost, MediaAttachment
from app.models.message import Message
from sqlalchemy import func as sqlfunc

from app.models.page_view import PageView
from app.schemas.user import UserCreate, UserList, UserOut, UserUpdate
from app.schemas.media import MediaPostCreate, MediaPostUpdate, MediaPostOut, MediaPostList, MediaAttachmentOut
from app.schemas.message import MessageCreate, MessageOut, MessageList
from app.schemas.common import Stats, PopularPost
from app.services.user_service import list_users, update_user, create_user, delete_user, toggle_user_active
from app.services.media_service import (
    list_media_posts, get_media_post, create_media_post,
    update_media_post, delete_media_post, add_attachment, delete_attachment
)
from app.services.message_service import list_messages, mark_message_read, delete_message

router = APIRouter()


# ============================
# 统计
# ============================

@router.get("/stats", response_model=Stats)
async def get_stats(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """获取后台统计数据（含扩展统计）"""
    total_users = db.query(User).count()
    total_media_posts = db.query(MediaPost).count()
    total_messages = db.query(Message).count()
    unread_messages = db.query(Message).filter(Message.is_read == False).count()
    total_page_views = db.query(MediaPost).with_entities(db.query(MediaPost).value(MediaPost.view_count)).scalar() or 0
    if total_media_posts > 0:
        total_page_views = db.query(sqlfunc.coalesce(sqlfunc.sum(MediaPost.view_count), 0)).scalar()

    # 热门文章 Top 10
    popular = db.query(MediaPost).order_by(MediaPost.view_count.desc()).limit(10).all()
    popular_posts = []
    for p in popular:
        popular_posts.append(PopularPost(
            id=p.id,
            title=p.title,
            view_count=p.view_count,
            cover_url=p.cover_url,
            is_published=p.is_published,
            attachments_count=len(p.attachments) if p.attachments else 0,
        ))

    return Stats(
        total_users=total_users,
        total_media_posts=total_media_posts,
        total_messages=total_messages,
        unread_messages=unread_messages,
        total_page_views=total_page_views,
        popular_posts=popular_posts,
    )


# ============================
# 用户管理
# ============================

@router.get("/users", response_model=UserList)
async def admin_list_users(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    role: str | None = Query(None, description="筛选角色"),
    is_active: bool | None = Query(None, description="筛选激活状态"),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员获取用户列表"""
    users, total = list_users(db, page=page, page_size=page_size, role=role, is_active=is_active)
    return UserList(
        total=total,
        items=[UserOut.model_validate(u) for u in users],
        page=page,
        page_size=page_size,
    )


@router.put("/users/{user_id}", response_model=UserOut)
async def admin_update_user(
    user_id: int,
    updates: UserUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员更新指定用户信息"""
    user = update_user(db, user_id, updates)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return UserOut.model_validate(user)


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def admin_create_user(
    data: UserCreate,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员创建新用户"""
    # 检查用户名是否已存在
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已被占用")
    # 检查邮箱是否已存在
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="邮箱已被注册")
    user = create_user(db, data)
    return UserOut.model_validate(user)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_user(
    user_id: int,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员删除用户"""
    # 不能删除自己
    if user_id == admin_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能删除自己的账号")
    if not delete_user(db, user_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")


@router.patch("/users/{user_id}/toggle-active", response_model=UserOut)
async def admin_toggle_user_active(
    user_id: int,
    admin_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """切换用户激活/禁用状态"""
    # 不能禁用自己
    if user_id == admin_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不能操作自己的账号")
    user = toggle_user_active(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return UserOut.model_validate(user)


@router.get("/users/export")
async def admin_export_users(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """导出用户数据 (CSV)"""
    users, _ = list_users(db, page=1, page_size=10000)

    import csv
    import io

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "用户名", "邮箱", "角色", "激活", "验证", "创建时间"])
    for u in users:
        writer.writerow([u.id, u.username, u.email, u.role, u.is_active, u.is_verified, u.created_at])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=users_export.csv"},
    )


# ============================
# 媒体管理
# ============================

@router.get("/media", response_model=MediaPostList)
async def admin_list_media(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    search: str | None = Query(None, description="搜索标题"),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员获取媒体文章列表"""
    posts, total = list_media_posts(db, page=page, page_size=page_size, search=search)
    return MediaPostList(
        total=total,
        items=[MediaPostOut.model_validate(p) for p in posts],
        page=page,
        page_size=page_size,
    )


@router.post("/media", response_model=MediaPostOut, status_code=status.HTTP_201_CREATED)
async def admin_create_media(
    data: MediaPostCreate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员创建媒体文章"""
    post = create_media_post(db, data)
    return MediaPostOut.model_validate(post)


@router.put("/media/{post_id}", response_model=MediaPostOut)
async def admin_update_media(
    post_id: int,
    data: MediaPostUpdate,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员更新媒体文章"""
    post = update_media_post(db, post_id, data)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文章不存在")
    return MediaPostOut.model_validate(post)


@router.delete("/media/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_media(
    post_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员删除媒体文章"""
    if not delete_media_post(db, post_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文章不存在")


@router.post("/media/upload")
async def admin_upload_media(
    file: UploadFile = File(...),
    post_id: int | None = Query(None, description="关联的文章ID"),
    file_type: str = Query("image", description="文件类型(image/video/panorama)"),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员上传媒体文件"""
    # 校验文件类型
    if file_type not in ("image", "video", "panorama"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不支持的文件类型")

    # 生成唯一文件名
    ext = os.path.splitext(file.filename or "unknown")[1] if file.filename else ".bin"
    unique_name = f"{uuid.uuid4().hex}{ext}"
    save_path = os.path.join("uploads/media", unique_name)

    # 保存文件
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)

    file_url = f"/uploads/media/{unique_name}"
    file_size = len(content)

    # 如果指定了文章ID，自动创建附件记录
    attachment = None
    if post_id:
        post = get_media_post(db, post_id)
        if not post:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文章不存在")
        attachment = add_attachment(
            db=db,
            post_id=post_id,
            file_type=file_type,
            file_url=file_url,
            original_name=file.filename,
            file_size=file_size,
        )

    return {
        "file_url": file_url,
        "file_size": file_size,
        "original_name": file.filename,
        "file_type": file_type,
        "attachment": MediaAttachmentOut.model_validate(attachment) if attachment else None,
    }


@router.delete("/media/attachments/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_attachment(
    attachment_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员删除附件"""
    if not delete_attachment(db, attachment_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="附件不存在")


# ============================
# 留言管理
# ============================

@router.get("/messages", response_model=MessageList)
async def admin_list_messages(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    is_read: bool | None = Query(None, description="筛选已读/未读"),
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员获取留言列表"""
    messages, total = list_messages(db, page=page, page_size=page_size, is_read=is_read)
    return MessageList(
        total=total,
        items=[MessageOut.model_validate(m) for m in messages],
        page=page,
        page_size=page_size,
    )


@router.patch("/messages/{message_id}/read", response_model=MessageOut)
async def admin_mark_message_read(
    message_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """标记留言为已读"""
    message = mark_message_read(db, message_id)
    if not message:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="留言不存在")
    return MessageOut.model_validate(message)


@router.delete("/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
async def admin_delete_message(
    message_id: int,
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """管理员删除留言"""
    if not delete_message(db, message_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="留言不存在")


# ============================
# 清理工具
# ============================

@router.post("/cleanup")
async def admin_cleanup_media(
    admin: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    """清理未使用的媒体文件"""
    import os

    media_dir = "uploads/media"
    if not os.path.exists(media_dir):
        return {"cleaned": 0, "message": "媒体目录不存在"}

    # 获取数据库中所有引用的文件URL
    used_urls = set()
    attachments = db.query(MediaAttachment).all()
    for att in attachments:
        used_urls.add(att.file_url)

    cleaned_count = 0
    for fname in os.listdir(media_dir):
        fpath = os.path.join(media_dir, fname)
        if os.path.isfile(fpath):
            file_url = f"/uploads/media/{fname}"
            if file_url not in used_urls:
                os.remove(fpath)
                cleaned_count += 1

    return {"cleaned": cleaned_count, "message": f"已清理 {cleaned_count} 个未使用的文件"}
