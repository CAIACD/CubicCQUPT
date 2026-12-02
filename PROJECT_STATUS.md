# ============================================================
# 方块重邮 (CubicCQUPT) — 项目备忘录
# ============================================================
# 注意：本文件曾包含服务器 IP、内网穿透隧道信息、宿主机内存用量
#       以及管理员明文口令，已全部移除。部署细节请见 docs/DEPLOY.md。

- **项目名**: 方块重邮 (CubicCQUPT)
- **用途**: Minecraft 服务器地图展示站
- **技术栈**: Vue 3 + Vite + TypeScript + Tailwind CSS + Element Plus + Pinia
               / FastAPI + SQLAlchemy 2.0 + JWT + SQLite
- **许可**: MIT（见 LICENSE）

---

## 架构概览

```
浏览器
  └── Nginx（TLS 终止、静态资源、反向代理）
        ├── /            → 前端容器（nginx，静态构建产物）
        ├── /api/        → 后端容器（FastAPI / Uvicorn）
        └── /uploads/    → 后端容器（上传文件）
```

- 前端：Vue 3 SPA，构建产物由 nginx 容器提供
- 后端：FastAPI，SQLite 存储，JWT 认证，bcrypt 密码哈希
- 部署：Docker Compose（见 `docker-compose.prod.yml`）

---

## 已确定的需求

### 页面结构
- [x] 入场 CSS 渐入动画（预留 Lottie/GIF 替换接口）
- [x] 全景主页（Pannellum，0.5°/s 自动旋转，拖拽暂停，5s 恢复）
- [x] 左侧导航栏（毛玻璃/白色背景两套样式）
- [x] 子页面：首页、地图、关于、联系
- [x] 登录/注册页面
- [x] 用户面板 / 管理后台
- [x] 底部 ICP 备案信息占位

### 功能
- [x] 360° 全景展示
- [x] 用户注册/登录（JWT）
- [x] 管理员后台
- [x] CSV 数据导出
- [x] 角色权限（user / admin）
- [x] 主页全景拖拽（pointer-events 方案）
- [x] 非首页白底 + 白导航栏

### 视觉风格
- **主题色**: 极简白（白色背景 + 灰色文字 + 蓝色 accent）
- 首页保持全景黑暗氛围（白色文字）
- 非首页使用白底 + 深色文字 + 蓝色高亮

---

## 进度

### ✅ Phase 1 — 静态骨架
Vue 3 + Vite 初始化、Pannellum 全景组件、入场动画、左侧导航、4 个页面路由、FastAPI 骨架、登录/注册/后台页面、底部备案占位。

### ✅ Phase 2 — 用户认证系统
管理员种子账号、JWT Token、登录状态持久化、管理后台 UI（用户表格 + CSV 导出）、导航标签响应式更新。

### ⏳ Phase 3 — 内容填充 + 管理功能完善
- 首页展示内容填充（MC 服务器介绍）
- 地图页接入真实数据 / 全景点位
- 关于页项目介绍完善
- 联系页对接后端留言功能
- 管理面板用户 CRUD
- 替换所有静态示例数据为真实后端数据

### ⏳ Phase 4 — 部署上线 + Docker 优化
- Docker Compose 部署测试
- Nginx 反向代理
- 性能优化（图片压缩、懒加载）
- 填写真实备案号
- 生产域名配置
- 项目维护文档

---

## 已知问题和限制

1. **全景图**: 当前 8192×4096 压缩至 5.6MB，质量 85%，可调整
2. **数据库**: SQLite（开发/小规模够用，后期可升级 PostgreSQL）
3. **上传限制**: 头像 5MB、媒体图片 30MB、视频 60MB、全景图 30MB
   （nginx 与后端双层校验，见 `nginx` 配置与 `upload_service.py`）

---

## 开发命令速查

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# 前端
cd frontend
npm ci
npm run dev          # 默认只监听 127.0.0.1:5173
npm run build        # 生产构建

# 生产
cp backend/.env.example backend/.env   # 填入 SECRET_KEY / ADMIN_PASSWORD
docker compose -f docker-compose.prod.yml up -d --build
```

---

## 管理员账号

首次启动时由 `backend/app/seed.py` 创建：

- 若设置了环境变量 `ADMIN_PASSWORD`，使用该值
- **若未设置，则自动生成一次性随机密码，并只在首次启动日志中打印一次**：
  ```bash
  docker compose -f docker-compose.prod.yml logs backend | grep "随机密码"
  ```

默认用户名由 `ADMIN_USERNAME` 控制（默认 `admin`）。
首次登录后请立即在「个人中心 → 修改密码」更换。
