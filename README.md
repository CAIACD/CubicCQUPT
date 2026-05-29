# CubicCQUPT (方块重邮)

> Minecraft 服务器「方块重邮」地图展示网站

## 项目结构

```
site_project/
├── frontend/          # Vue 3 + Vite 前端
│   ├── src/
│   │   ├── components/   # 组件
│   │   ├── views/        # 页面
│   │   ├── router/       # 路由
│   │   ├── stores/       # Pinia 状态管理
│   │   ├── api/          # API 请求层
│   │   ├── composables/  # 组合式函数
│   │   ├── types/        # TypeScript 类型
│   │   └── assets/       # 静态资源
│   └── ...
├── backend/           # FastAPI 后端
│   ├── app/
│   │   ├── routers/      # 路由模块
│   │   ├── models/       # 数据库模型
│   │   ├── schemas/      # Pydantic Schema
│   │   ├── services/     # 业务逻辑
│   │   └── dependencies/ # 依赖注入
│   └── ...
├── docker-compose.yml # Docker 编排
└── README.md
```

## 快速开始

### 前端开发

```bash
cd frontend
npm install
npm run dev
```

### 后端开发

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Docker

```bash
docker-compose up -d
```

## 特性

- 极简白主题设计
- 360° 全景地图展示（Pannellum）
- 入场动画效果
- 管理员后台与角色权限
- JWT 认证
- 数据导出功能
- Docker 部署
