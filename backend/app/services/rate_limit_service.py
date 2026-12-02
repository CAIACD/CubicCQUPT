# ============================================================
# CubicCQUPT Backend — 轻量内存限流
# 用于登录 / 注册等未认证接口的暴力破解缓解
# ============================================================
# 说明：
#   这是「单进程内存」实现，随 uvicorn worker 数量线性放大，
#   重启即清空。它的定位是纵深防御的一层，不是唯一防线；
#   nginx 侧的 limit_req 才是第一道闸门。

from __future__ import annotations

import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, Request, status


class SlidingWindowLimiter:
    """滑动窗口限流器"""

    def __init__(self, max_attempts: int, window_seconds: int) -> None:
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _prune(self, key: str, now: float) -> deque[float]:
        bucket = self._hits[key]
        cutoff = now - self.window_seconds
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        return bucket

    def is_limited(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            bucket = self._prune(key, now)
            return len(bucket) >= self.max_attempts

    def hit(self, key: str) -> None:
        now = time.monotonic()
        with self._lock:
            bucket = self._prune(key, now)
            bucket.append(now)

    def reset(self, key: str) -> None:
        with self._lock:
            self._hits.pop(key, None)


# 登录：每 IP 每分钟最多 8 次尝试
login_limiter = SlidingWindowLimiter(max_attempts=8, window_seconds=60)
# 注册：每 IP 每小时最多 5 个账号
register_limiter = SlidingWindowLimiter(max_attempts=5, window_seconds=3600)


def client_ip(request: Request) -> str:
    """取真实客户端 IP。

    注意：只有在确认 nginx 会覆盖 X-Forwarded-For 时才可信
    （本项目的 nginx 配置里用的是 $proxy_add_x_forwarded_for，
    会保留客户端自带的值，因此取最后一跳更稳妥）。这里简化处理，
    取最右侧的一段作为直连代理写入的值。
    """
    xff = request.headers.get("x-forwarded-for")
    if xff:
        parts = [p.strip() for p in xff.split(",") if p.strip()]
        if parts:
            return parts[-1]
    real = request.headers.get("x-real-ip")
    if real:
        return real.strip()
    return request.client.host if request.client else "unknown"


def enforce(limiter: SlidingWindowLimiter, request: Request, scope: str) -> None:
    """超限则抛 429"""
    key = f"{scope}:{client_ip(request)}"
    if limiter.is_limited(key):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="请求过于频繁，请稍后再试",
        )
    limiter.hit(key)
