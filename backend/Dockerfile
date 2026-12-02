# ============================================================
# CubicCQUPT Backend — Dockerfile
# ============================================================
# 安全设计：
#   * 容器以非 root 用户 appuser 运行
#   * 入口脚本以 root 启动，仅做一步 chown（修正已存在的 named volume
#     属主），然后立刻 setuid 降权，uvicorn 始终以 appuser 身份运行
#   * 降权用纯 Python 标准库实现，构建期不需要 apt-get
# ============================================================

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 先装依赖（利用层缓存）
# 可选构建参数：网络慢时用镜像源加速，默认仍使用 PyPI
#   docker build --build-arg PIP_INDEX_URL=http://mirrors.cloud.aliyuncs.com/pypi/simple/ .
ARG PIP_INDEX_URL=""
COPY requirements.txt .
RUN set -eux; \
    if [ -n "$PIP_INDEX_URL" ]; then \
        host=$(echo "$PIP_INDEX_URL" | sed -E 's#^https?://([^/]+).*#\1#'); \
        pip install --no-cache-dir --retries 8 --timeout 90 \
            --index-url "$PIP_INDEX_URL" --trusted-host "$host" -r requirements.txt; \
    else \
        pip install --no-cache-dir --retries 8 --timeout 90 -r requirements.txt; \
    fi

# 复制代码
COPY . .

# 创建非 root 用户与数据目录
RUN groupadd -r appuser \
 && useradd -r -g appuser -d /app -s /sbin/nologin appuser \
 && mkdir -p /app/data /app/uploads/avatars /app/uploads/media /app/uploads/panorama \
 && chown -R appuser:appuser /app

COPY docker-entrypoint.py /usr/local/bin/docker-entrypoint.py
RUN chmod +x /usr/local/bin/docker-entrypoint.py

EXPOSE 8000

ENTRYPOINT ["python3", "/usr/local/bin/docker-entrypoint.py"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
