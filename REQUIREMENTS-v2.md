# CubicCQUPT 需求分析与技术方案（重构版 v2.0）

文档版本：v2.0  
编制日期：2026-05-25  
项目英文名：CubicCQUPT  
项目中文名：方块重邮

---

## 0. 项目背景

CubicCQUPT（方块重邮）是一个基于 Minecraft 的重庆邮电大学校园重建项目。需要一个官方网站承载全景浏览、影像资料、社区联系等功能，并提供一个干净的管理后台。

**重构原因：** 当前版本经历多次迭代修补，代码质量参差不齐、功能逻辑不一致、UI 组件使用混乱。基于已有经验，重新设计整体架构。

**项目目标：**
- 360° 全景浏览体验的入口页面
- 影像资料展示（图片/全景图/视频）
- 访客留言功能
- 管理员后台管理内容 + 数据看板
- 代码严格模块化，结构清晰

---

## 1. 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端框架 | Vue 3 + Vite + TypeScript | |
| UI 组件库 | Element Plus | 全面使用，不自造组件 |
| 样式方案 | Tailwind CSS | 辅助布局 |
| 状态管理 | Pinia | 用户认证状态 |
| HTTP 请求 | Axios | 统一封装，自动附加 JWT |
| 全景库 | Pannellum | 360° 展示 |
| 富文本编辑器 | vue-quill | 文章内容编辑 |
| 后端框架 | FastAPI | |
| ORM | SQLAlchemy 2.0 | |
| 数据库 | SQLite | 开发/生产一致 |
| 认证 | JWT | |

---

## 2. 页面结构

| 路由 | 页面 | 说明 |
|------|------|------|
| `/` | Home | 360° 全景背景，覆盖导航+文字 |
| `/map` | Map | 全景点位/地图信息（预留） |
| `/media` | Media | 文章卡片网格 |
| `/media/:id` | MediaDetail | 富文本内容 + 附件展示 |
| `/about` | About | 项目介绍 + 鸣谢 |
| `/contact` | Contact | 留言提交表单 |
| `/login` | Login | |
| `/dashboard` | Dashboard | 管理后台（管理员专用） |

---

## 3. 管理后台结构

Tab 切换布局。统计信息在 Tab 切换时自动刷新。

### Tab 1：个人信息 ProfilePanel

| 字段 | 组件 |
|------|------|
| 头像 | `el-avatar` + `el-upload` 更换，hover 提示 |
| 用户信息 | `el-card` + `el-descriptions`（用户名/邮箱/角色/状态/注册时间） |
| 角色/状态 | `el-tag`（管理员红色、用户灰色、已激活绿色、未激活红色） |
| 修改密码 | `el-dialog` + `el-form` 弹窗 |
| 退出登录 | `el-button` |

### Tab 2：数据看板 DataDashboard

**功能：** 网站核心指标可视化展示

**展示内容：**
- 总访问量（页面 PV）
- 文章总浏览量（各文章 PV 之和）
- 热门文章排行（浏览量前 10，`el-table` 显示标题 + 浏览量 + 附件类型标签）
- 近期趋势（预留图表接口）
- 统计卡片行：注册用户 / 影像文章 / 留言总数 / 未读留言

**技术说明：**
- MediaPost 模型新增 `view_count` 字段（int, default=0）
- 公开接口 `/api/v1/media/posts/:id` 每次访问时 +1
- 管理员接口 GET `/api/v1/admin/stats` 返回扩展统计

### Tab 3：用户管理 UserManager

- 列表：`el-table`（ID / 用户名 / 邮箱 / 角色 / 启用 / 注册时间 / 操作）
- 操作：编辑弹窗、删除确认、启用/禁用 switch
- 创建：内联表单（用户名/邮箱/密码/角色）
- 导出 CSV

### Tab 4：影像资料 MediaManager

**列表：** `el-table`
- 封面缩略图（`el-image`，60x40）
- 标题
- 浏览量（`view_count`）
- 发布状态（`el-tag`）
- 附件类型分布（全景/视频/图片标签）
- 更新时间
- 操作：编辑 / 删除

**创建/编辑弹窗：**
- `el-form label-position="top"`（Quill 独占整行，杜绝重叠）
- 标题：`el-input`
- 内容：QuillEditor，容器高度 260px 固定，`overflow-y: auto`

- **插入附件到内容中：**
  - 附件上传后生成一个可点击的「插入」按钮
  - 点击后在 Quill 光标位置插入占位标签，如 `[全景图：filename.jpg]` 或 `[视频：filename.mp4]`
  - 保存时占位标签随内容一起保存为 HTML
  - 前台详情页渲染时，将占位标签替换为对应的渲染组件（Pannellum / 视频播放器）
  - 这样全景图和视频可以出现在文章内容的任意位置，而不是统一堆在底部

- 封面图：`el-upload` 直接上传 + 预览 + 删除，同时保留 URL 粘贴备选
- 附件列表：`el-tag` 类型标签 + 文件名 + 删除按钮 + 插入按钮
- 新附件上传：`el-select` 选类型（图片/视频/全景图）+ `el-upload`
- 发布开关：`el-switch`

**附件管理规则：**
- 创建文章后自动进入编辑模式，才能添加附件
- 附件上传自动关联当前文章 ID
- 附件可以在内容中指定位置插入
- 未插入的附件显示在文章底部

### Tab 5：留言管理 MessageManager

- 列表：`el-table`（留言者 / 邮箱 / 内容 / 状态 / 时间 / 操作）
- 操作：标为已读、删除

### Tab 6：关于页面 AboutEditor

- 预览：两个 `el-card` 并排（项目概览 + 鸣谢预览）
- 编辑弹窗：
  - 项目概览：QuillEditor（与文章相同配置）
  - 鸣谢列表：`el-table` 内联编辑（**姓名 / 角色 / 补充说明** 三列，可增删行），不用 raw JSON

---

## 4. 数据模型

### 4.1 User

| 字段 | 类型 | 说明 |
|------|------|------|
| id | int PK | |
| username | str unique | |
| email | str unique | |
| hashed_password | str | |
| avatar_url | str? | |
| role | str | `user` / `admin` |
| is_active | bool | |
| created_at | datetime | |
| updated_at | datetime | |

### 4.2 MediaPost

| 字段 | 类型 | 说明 |
|------|------|------|
| id | int PK | |
| title | str | |
| content | text | HTML 富文本（含附件占位标签） |
| cover_url | str? | |
| is_published | bool | |
| view_count | int | 浏览量，每次公开详情页访问 +1 |
| created_at | datetime | |
| updated_at | datetime | |

### 4.3 MediaAttachment

| 字段 | 类型 | 说明 |
|------|------|------|
| id | int PK | |
| media_post_id | FK | |
| file_type | enum | `image` / `video` / `panorama` |
| file_url | str | |
| original_name | str? | |
| file_size | int? | |
| sort_order | int | |
| embed_token | str? | 唯一嵌入标记，用于内容中定位替换 |
| created_at | datetime | |

### 4.4 Message

| 字段 | 类型 | 说明 |
|------|------|------|
| id | int PK | |
| name | str | |
| email | str? | |
| content | text | |
| is_read | bool | |
| created_at | datetime | |

### 4.5 AboutContent

| 字段 | 类型 | 说明 |
|------|------|------|
| id | int PK | |
| overview | text | HTML |
| credits | text | JSON 数组 |
| updated_at | datetime | |

---

## 5. API 设计

### 公开接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/media/posts` | 影像列表（已发布） |
| GET | `/api/v1/media/posts/:id` | 影像详情（view_count +1） |
| GET | `/api/v1/about/public` | 关于页面内容 |
| POST | `/api/v1/message/submit` | 提交留言 |
| POST | `/api/v1/auth/login` | 登录 |
| POST | `/api/v1/auth/register` | 注册 |
| POST | `/api/v1/auth/refresh` | 刷新 Token |

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/user/me` | 当前用户信息 |
| PUT | `/api/v1/user/me` | 更新个人信息 |
| PUT | `/api/v1/user/password` | 修改密码 |
| POST | `/api/v1/user/avatar` | 上传头像 |

### 管理接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/admin/stats` | 统计（含扩展数据） |
| GET/POST | `/api/v1/admin/users` | 用户列表 / 创建 |
| PUT/DELETE | `/api/v1/admin/users/:id` | 更新 / 删除用户 |
| PATCH | `/api/v1/admin/users/:id/toggle-active` | 切换启用/禁用 |
| GET | `/api/v1/admin/users/export` | 导出 CSV |
| GET/POST | `/api/v1/admin/media` | 文章列表 / 创建 |
| PUT/DELETE | `/api/v1/admin/media/:id` | 更新 / 删除文章 |
| POST | `/api/v1/admin/media/upload` | 上传文件（可选关联文章） |
| DELETE | `/api/v1/admin/media/attachments/:id` | 删除附件 |
| GET | `/api/v1/admin/messages` | 留言列表 |
| DELETE | `/api/v1/admin/messages/:id` | 删除留言 |
| PATCH | `/api/v1/admin/messages/:id/read` | 标记已读 |
| GET/PUT | `/api/v1/about/admin` | 获取 / 更新关于页内容 |

---

## 6. 附件插入内容机制（核心设计）

**需求：** 全景图和视频可以出现在文章内容的指定位置，而不是统一堆在文章底部。

**实现方案：**

1. 附件上传后，后端返回带有 `embed_token`（唯一短标识）的数据
2. 前端在附件列表中为每个附件增加「插入到内容」按钮
3. 点击后，在 Quill 编辑器当前光标位置插入占位文本：
   - 全景图：`[[panorama:token]]`
   - 视频：`[[video:token]]`
   - 图片：`[[image:token]]`
4. 保存文章时，占位文本作为普通 HTML 内容保存
5. 前台详情页渲染时，后端返回的 `content` 中解析 `[[type:token]]` 标记
   - 替换为对应的渲染组件（span + 动态组件或 iframe）
6. 未在内容中引用的附件仍然显示在文章底部的附件区

**备选方案（更简单）：**
- 直接在内容中使用带 data 属性的 HTML 标签，Quill 可以保留自定义 HTML
- 例如：`<span class="media-embed" data-type="panorama" data-url="/uploads/xxx.jpg"></span>`
- 前台渲染时用 JS 扫描 `.media-embed` 并替换为对应组件
- 这样不需要额外的 embed_token 系统

---

## 7. 数据看板内容

**统计 API 返回扩展字段：**

```
{
  total_users, total_media_posts, total_messages, unread_messages,
  total_page_views,           // 所有文章浏览量之和
  popular_posts: [            // 热门文章 Top 10
    { id, title, view_count, cover_url, is_published, attachments_count }
  ]
}
```

**前端展示：**
- 统计卡片行（4 格）
- 总访问量 + 文章浏览量（两个大数字）
- 热门文章排行：`el-table` 精简版（排名 / 标题 / 浏览量 / 附件数 / 状态）

---

## 8. 目录结构（前端，严格模块化）

```
frontend/src/
├── main.ts
├── App.vue
├── style.css
├── env.d.ts
│
├── router/
│   └── index.ts
│
├── stores/
│   └── auth.ts
│
├── types/
│   ├── api.ts
│   ├── user.ts
│   ├── media.ts
│   ├── message.ts
│   └── about.ts
│
├── api/
│   ├── request.ts
│   ├── auth.ts
│   ├── user.ts
│   ├── media.ts
│   ├── message.ts
│   └── admin.ts
│
├── views/
│   ├── HomeView.vue
│   ├── MapView.vue
│   ├── MediaView.vue
│   ├── MediaDetailView.vue
│   ├── AboutView.vue
│   ├── ContactView.vue
│   ├── LoginView.vue
│   ├── RegisterView.vue
│   └── DashboardView.vue
│
├── components/
│   ├── animation/
│   │   └── EntryAnimation.vue
│   ├── layout/
│   │   ├── AppLayout.vue
│   │   ├── SideNav.vue
│   │   └── FooterBar.vue
│   ├── admin/
│   │   ├── ProfilePanel.vue
│   │   ├── DataDashboard.vue     # NEW: 数据看板
│   │   ├── UserManager.vue
│   │   ├── MediaManager.vue
│   │   ├── MessageManager.vue
│   │   └── AboutEditor.vue
│   └── media/
│       ├── MediaCard.vue          # 文章卡片
│       ├── MediaEmbed.vue         # 附件嵌入渲染组件
│       └── PanoramaViewer.vue     # 全景查看封装
│
└── composables/
    ├── usePanorama.ts
    ├── useMediaEmbed.ts           # NEW: 附件嵌入逻辑
    └── useStats.ts               # NEW: 统计逻辑
```

---

## 9. 设计约束（硬性规则，不得违反）

1. **所有表单用 `el-form` + `el-form-item`**，不自造 div+label
2. **Quill 编辑器始终使用 `label-position="top"`**，杜绝布局冲突
3. **附件上传纳入文章编辑弹窗内**，不另开独立弹窗
4. **每个组件只做一件事**，单文件不超过 400 行，超长必须拆分
5. **所有弹窗共享 `clean-dialog` 样式类**，视觉统一
6. **鸣谢编辑使用 `el-table` 内联编辑**，不接受 raw JSON
7. **封面图直接上传**（URL 粘贴作为备选方案，不可替代主路径）
8. **数据变更后统一触发 `statsChange` 事件**刷新统计
9. **模块间通信使用 emit / props**，不跨组件直接操作 store
10. **附件指定位置插入使用 embed_token 机制**，解析后在前台渲染
11. **英文命名统一使用 CubicCQUPT**，代码、注释、文件名均保持一致

---

## 10. 实施步骤（每个阶段完成后验证再进入下一阶段）

| 阶段 | 内容 | 涉及文件 |
|------|------|----------|
| 1 | 骨架恢复：路由/布局/全景/导航 | AppLayout, SideNav, FooterBar, EntryAnimation, router |
| 2 | 用户系统：登录/注册/认证/角色 | stores/auth, api/auth, LoginView, RegisterView |
| 3 | 管理后台核心：个人信息 + 用户管理 + 数据看板 | ProfilePanel, UserManager, DataDashboard, api/admin |
| 4 | 影像资料模块：列表 + 编辑弹窗 + 附件 + 嵌入 | MediaManager, MediaEmbed, api/media, types/media |
| 5 | 前台影像展示 | MediaView, MediaDetailView, PanoramaViewer |
| 6 | 留言模块 | ContactView, MessageManager, api/message |
| 7 | 关于页面 | AboutView, AboutEditor, api/about |
| 8 | 整体联调 + 性能优化 + 美化 | 全量回归测试 |

---

## 11. 扩展预留

- 音频附件（`voice`）类型
- 地图页全景点位标记（集成 Leaflet 或百度地图）
- 多语言切换（vue-i18n）
- 图片懒加载（v-lazy）
- 视频自适应分辨率（HLS / DASH）
- 文章标签 / 分类系统
- 站点 PV/UV 详细统计（图表库）
