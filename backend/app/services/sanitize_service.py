# ============================================================
# CubicCQUPT Backend — HTML 清洗服务
# 用于所有富文本入库前的白名单净化（防存储型 XSS）
# ============================================================

from __future__ import annotations

import nh3

# 允许的标签：排版、图片、链接、基础表格
_ALLOWED_TAGS = {
    "p", "br", "hr", "div", "span",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "strong", "b", "em", "i", "u", "s", "del", "mark", "small", "sub", "sup",
    "ul", "ol", "li",
    "blockquote", "pre", "code",
    "a", "img",
    "table", "thead", "tbody", "tr", "th", "td",
    "figure", "figcaption",
}

# 允许的属性：不含任何 on* 事件属性，不含 style（style 可被用于 UI 伪装）
_ALLOWED_ATTRS = {
    # 注意：rel 由 link_rel 参数自动注入，不能再出现在这里（nh3 会报错）
    "a": {"href", "title", "target"},
    "img": {"src", "alt", "title", "width", "height", "loading"},
    "th": {"colspan", "rowspan"},
    "td": {"colspan", "rowspan"},
    "code": {"class"},
    "pre": {"class"},
}

_ALLOWED_URL_SCHEMES = {"http", "https", "mailto"}


def clean_html(value: str | None) -> str | None:
    """对 HTML 做白名单净化。

    - 移除 <script> / <iframe> / <object> / <svg> 等可执行或可嵌入标签
    - 移除所有 on* 事件属性
    - 限制 URL scheme，阻断 javascript: / data: 等
    - 自动为 <a> 补 rel="noopener noreferrer"
    """
    if value is None:
        return None
    if not isinstance(value, str):
        return value
    return nh3.clean(
        value,
        tags=_ALLOWED_TAGS,
        attributes=_ALLOWED_ATTRS,
        url_schemes=_ALLOWED_URL_SCHEMES,
        link_rel="noopener noreferrer",
    )


def clean_plain(value: str | None) -> str | None:
    """把 HTML 全部剥离，只保留纯文本（用于姓名等字段）"""
    if value is None:
        return None
    if not isinstance(value, str):
        return value
    return nh3.clean(value, tags=set(), attributes={})
