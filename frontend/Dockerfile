# ============================================================
# CubicCQ Frontend — Dockerfile
# Vue 3 + Vite 前端构建
# ============================================================
# 安全设计：
#   * npm ci --ignore-scripts —— 不执行依赖包的 install 脚本，
#     阻断 npm 供应链攻击（如 2026 年 Mini Shai-Hulud）的自动执行
#   * 运行阶段使用 nginx-unprivileged 镜像，以非 root 用户监听 8080
# ============================================================

FROM node:20-alpine AS build

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY . .
RUN npm run build

# 生产阶段：非特权 nginx（默认监听 8080）
FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 8080
