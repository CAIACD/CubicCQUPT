# ============================================================
# CubicCQUPT (方块重邮) — 根 Dockerfile 示例
# 可根据需要将前后端分别构建
# 实际构建请参考各子目录内的 Dockerfile
# ============================================================

# 此文件仅为根目录占位，构建请使用各子目录 Dockerfile
FROM alpine:latest
CMD ["echo", "Build frontend/ or backend/ separately"]
