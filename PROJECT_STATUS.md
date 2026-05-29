# ============================================================
# 方块重邮 (CubicCQUPT) — 项目备忘录
# ============================================================

- **项目名**: 方块重邮 (CubicCQUPT)
- **用途**: Minecraft 服务器地图展示站
- **访问地址**: http://101.133.131.125:5173/
- **项目目录**: /tmp/site_project/
- **Git**: master 分支，3 个提交

---

## 技术栈约定
- **前端**: Vue 3 + Vite + TypeScript + Tailwind CSS + Element Plus + Pinia
- **后端**: FastAPI + SQLAlchemy 2.0 + Alembic + JWT + SQLite
- **全景库**: Pannellum（通过 <script> 标签加载，使用 window.pannellum.viewer()）
- **部署**: Docker Compose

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
- [x] 360° 全景展示（已用 DJI 航拍图）
- [x] 用户注册/登录（JWT）
- [x] 管理员后台（admin/admin123）
- [x] CSV 数据导出
- [x] 角色权限（user / admin）
- [ ] 主页全景拖拽（已修复，pointer-events 方案）
- [ ] 非首页白底+白导航栏（已完成）

### 视觉风格
- **主题色**: 极简白（白色背景 + 灰色文字 + 蓝色 accent）
- 首页保持全景黑暗氛围（白色文字）
- 非首页使用白底 + 深色文字 + 蓝色高亮

---

## 进度（Phase 1-4）
### ✅ Phase 1 — 静态骨架（已完成）
- Vue 3 + Vite 项目初始化
- Pannellum 全景组件
- 入场动画
- 左侧导航栏
- 4 个子页面路由
- FastAPI 后端骨架
- 登录/注册/管理后台页面
- 底部备案占位

### ✅ Phase 2 — 用户认证系统（已完成）
- 管理员种子账号（admin/admin123）
- JWT Token 修复（sub 字段必须是字符串）
- 登录状态持久化（刷新保持登录）
- 管理后台 UI（用户表格 + CSV 导出）
- 导航标签响应式更新

### ⏳ Phase 3 — 内容填充 + 管理功能完善（待开始）
- 首页展示内容填充（MC 服务器介绍）
- 地图页接入真实数据 / 全景点位
- 关于页项目介绍完善
- 联系页对接后端留言功能
- 管理面板用户 CRUD
- 替换所有静态示例数据为真实后端数据

### ⏳ Phase 4 — 部署上线 + Docker 优化（待开始）
- Docker Compose 部署测试
- Nginx 反向代理
- 性能优化（图片压缩、懒加载）
- 填写真实备案号
- 生产域名配置
- 项目维护文档

---

## 已知问题和限制
1. **全景图**: 当前 8192×4096 压缩至 5.6MB，质量 85%，可调整
2. **内网穿透**: 通过 frpc 转发到 101.133.131.125:5173
3. **数据库**: SQLite（开发用，后期可升级 PostgreSQL）
4. **内存**: 宿主机内存紧张（剩余 140MB），MC 服务器吃 1.7G

---

## 开发命令速查
```bash
# 启动后端
cd /tmp/site_project/backend
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 启动前端
cd /tmp/site_project/frontend
npm run dev

# 内网穿透 frpc
sudo systemctl restart frpc-8100.service
```

## 管理员账号
- 用户名: admin
- 密码: admin123
- 角色: admin
