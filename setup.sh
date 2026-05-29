#!/bin/bash
# ============================================================
# CubicCQUPT (方块重邮) — 一键部署脚本
# 
# 用法: chmod +x setup.sh && ./setup.sh
# 
# 这个脚本会:
#   1. 检查 Docker 环境
#   2. 引导你填写域名/密钥/管理员密码
#   3. 生成 .env 配置
#   4. 构建 Docker 镜像
#   5. 启动服务
# ============================================================

set -e

# ---------- 颜色 ----------
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

info()  { echo -e "${BLUE}[INFO]${NC} $1"; }
ok()    { echo -e "${GREEN}[OK]${NC} $1"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
err()   { echo -e "${RED}[ERROR]${NC} $1"; }
prompt(){ echo -e "${BLUE}?${NC} $1"; }

# ---------- Banner ----------
echo ""
echo "========================================"
echo "  方块重邮 (CubicCQUPT) — 一键部署"
echo "========================================"
echo ""

# ---------- 1. 环境检查 ----------
info "检查 Docker 环境..."

if ! command -v docker &>/dev/null; then
    err "Docker 未安装！请先安装 Docker: https://docs.docker.com/engine/install/"
    exit 1
fi

if ! docker compose version &>/dev/null; then
    err "Docker Compose 未安装！"
    exit 1
fi

ok "Docker $(docker --version | cut -d' ' -f3 | tr -d ',')"
ok "Docker Compose $(docker compose version | awk '{print $4}' | tr -d 'v')"

# ---------- 2. 配置收集 ----------
echo ""
info "开始配置部署参数..."
echo "（直接回车使用默认值）"
echo ""

# 域名
DEFAULT_DOMAIN="localhost"
prompt "请输入你的域名或 IP 地址"
read -p "  (默认: $DEFAULT_DOMAIN) > " DOMAIN
DOMAIN="${DOMAIN:-$DEFAULT_DOMAIN}"
ok "域名: $DOMAIN"

# 管理员用户名
DEFAULT_ADMIN_USER="admin"
prompt "请输入管理员用户名"
read -p "  (默认: $DEFAULT_ADMIN_USER) > " ADMIN_USER
ADMIN_USER="${ADMIN_USER:-$DEFAULT_ADMIN_USER}"
ok "管理员: $ADMIN_USER"

# 管理员密码（自动生成）
DEFAULT_ADMIN_PASS=$(openssl rand -base64 12 2>/dev/null || echo "CubicCQ$(date +%s)")
prompt "请输入管理员密码（留空将自动生成）"
read -s -p "  (留空自动生成) > " ADMIN_PASS
echo ""
ADMIN_PASS="${ADMIN_PASS:-$DEFAULT_ADMIN_PASS}"
ok "管理员密码已设置"

# 管理员邮箱
DEFAULT_ADMIN_EMAIL="admin@${DOMAIN}"
prompt "请输入管理员邮箱"
read -p "  (默认: $DEFAULT_ADMIN_EMAIL) > " ADMIN_EMAIL
ADMIN_EMAIL="${ADMIN_EMAIL:-$DEFAULT_ADMIN_EMAIL}"
ok "管理员邮箱: $ADMIN_EMAIL"

# 生成随机 SECRET_KEY
SECRET_KEY=$(openssl rand -hex 32 2>/dev/null || echo "dev-secret-key-$(date +%s)")
ok "JWT 密钥已生成"

# ---------- 3. 写入配置 ----------
echo ""
info "写入配置..."

# 后端 .env
cat > backend/.env << EOF
# ============================================================
# CubicCQUPT Backend — 环境配置（由 setup.sh 自动生成）
# ============================================================
SECRET_KEY=${SECRET_KEY}
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
DATABASE_URL=sqlite:///./data/cubiccq.db
HOST=0.0.0.0
PORT=8000
FRONTEND_URL=http://${DOMAIN}
EOF
ok "backend/.env 已生成"

# 设置环境变量供 docker-compose 使用
export ADMIN_USERNAME="$ADMIN_USER"
export ADMIN_PASSWORD="$ADMIN_PASS"
export ADMIN_EMAIL="$ADMIN_EMAIL"

# ---------- 4. 构建 ----------
echo ""
info "构建 Docker 镜像..."
echo "（首次构建可能需要 2-5 分钟）"
echo ""

docker compose -f docker-compose.prod.yml build

ok "镜像构建完成"

# ---------- 5. 启动 ----------
echo ""
info "启动服务..."

docker compose -f docker-compose.prod.yml up -d

echo ""
# 等待后端启动
info "等待后端启动..."
sleep 3

# 检查服务状态
if docker compose -f docker-compose.prod.yml ps --status running | grep -q "cubiccq"; then
    ok "服务已启动"
else
    warn "服务状态异常，查看日志: docker compose -f docker-compose.prod.yml logs"
fi

# ---------- 6. 验证 ----------
echo ""
info "验证服务..."

# 健康检查
for i in 1 2 3 4 5; do
    if curl -sf http://localhost/api/health > /dev/null 2>&1; then
        ok "后端 API 响应正常"
        break
    fi
    if [ $i -eq 5 ]; then
        warn "后端 API 未响应，请稍后检查: curl http://localhost/api/health"
    fi
    sleep 2
done

# 测试前端
if curl -sf http://localhost/ > /dev/null 2>&1; then
    ok "前端页面可访问"
else
    warn "前端页面暂未响应，请稍后访问 http://localhost"
fi

# ---------- 7. 完成 ----------
echo ""
echo "========================================"
echo -e "  ${GREEN}部署完成！${NC}"
echo "========================================"
echo ""
echo -e "  ${YELLOW}网站地址:${NC}  http://${DOMAIN}"
echo ""
echo -e "  ${YELLOW}管理员账号:${NC}"
echo "    用户名: ${ADMIN_USER}"
echo "    密码:   ${ADMIN_PASS}"
echo ""
echo -e "  ${YELLOW}常用命令:${NC}"
echo "    查看日志:  docker compose -f docker-compose.prod.yml logs -f"
echo "    重启服务:  docker compose -f docker-compose.prod.yml restart"
echo "    停止服务:  docker compose -f docker-compose.prod.yml down"
echo ""
echo -e "  ${YELLOW}⚠  重要:${NC}"
echo "    密码和密钥已写入 backend/.env，请妥善保管！"
echo "    如需配置 HTTPS，请使用 Nginx 反向代理或运行:"
echo "      sudo apt install certbot python3-certbot-nginx"
echo "      sudo certbot --nginx -d ${DOMAIN}"
echo ""
echo "========================================"
