# ============================================================
# CubicCQUPT Backend — 公开媒体展示路由
# ============================================================

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.media import MediaPost
from app.models.page_view import PageView
from app.schemas.media import MediaPostOut, MediaPostList
from app.services.media_service import list_media_posts, get_media_post

router = APIRouter()


@router.get("/posts", response_model=MediaPostList)
async def get_media_posts(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(12, ge=1, le=50, description="每页数量"),
    search: str | None = Query(None, description="搜索标题"),
    db: Session = Depends(get_db),
):
    """公开接口：获取已发布的媒体文章列表"""
    posts, total = list_media_posts(db, page=page, page_size=page_size, is_published=True, search=search)
    return MediaPostList(
        total=total,
        items=[MediaPostOut.model_validate(p) for p in posts],
        page=page,
        page_size=page_size,
    )


@router.get("/posts/{post_id}", response_model=MediaPostOut)
async def get_media_post_detail(
    post_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    """公开接口：获取媒体文章详情（自动记录浏览量，同IP同天去重）"""
    post = get_media_post(db, post_id)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文章不存在")
    if not post.is_published:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文章不存在")

    # 浏览量统计：同 IP 同天只计一次
    client_ip = request.client.host if request.client else "unknown"
    today = date.today()
    existing = db.query(PageView).filter(
        PageView.post_id == post_id,
        PageView.ip == client_ip,
        PageView.view_date == today,
    ).first()
    if not existing:
        pv = PageView(post_id=post_id, ip=client_ip, view_date=today)
        db.add(pv)
        post.view_count = (post.view_count or 0) + 1
        db.commit()

    return MediaPostOut.model_validate(post)
