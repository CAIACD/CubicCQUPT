# ============================================================
# CubicCQUPT Backend — 通用 Pydantic Schema
# 统计数据等
# ============================================================

from pydantic import BaseModel


class PopularPost(BaseModel):
    """热门文章简略信息"""
    id: int
    title: str
    view_count: int
    cover_url: str | None = None
    is_published: bool
    attachments_count: int = 0


class Stats(BaseModel):
    """后台统计数据"""
    total_users: int = 0
    total_media_posts: int = 0
    total_messages: int = 0
    unread_messages: int = 0
    total_page_views: int = 0
    popular_posts: list[PopularPost] = []
