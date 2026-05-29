# CubicCQUPT Backend

> 方块重邮服务器后端 — FastAPI + SQLAlchemy 2.0 + Alembic + JWT

## 技术栈

- **FastAPI** — 高性能异步 Web 框架
- **SQLAlchemy 2.0** — ORM（SQLite 数据库）
- **Alembic** — 数据库迁移
- **python-jose** — JWT Token 签发与验证
- **passlib + bcrypt** — 密码哈希
- **Pydantic v2** — 数据验证

## 项目结构

```
backend/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置类
│   ├── database.py          # 数据库引擎
│   ├── routers/             # 路由模块
│   │   ├── auth.py          # 认证路由
│   │   ├── user.py          # 用户路由
│   │   └── admin.py         # 管理后台路由
│   ├── models/              # SQLAlchemy 模型
│   │   └── user.py          # 用户模型
│   ├── schemas/             # Pydantic Schema
│   │   ├── auth.py          # 认证 Schema
│   │   └── user.py          # 用户 Schema
│   ├── services/            # 业务逻辑
│   │   ├── auth_service.py  # 认证服务
│   │   └── user_service.py  # 用户服务
│   └── dependencies/        # 依赖注入
│       └── auth_deps.py     # 认证依赖
├── alembic/                 # 数据库迁移
├── requirements.txt
├── .env
└── README.md
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 复制环境变量
cp .env .env.local  # 修改 SECRET_KEY

# 启动
uvicorn app.main:app --reload

# API 文档
# http://localhost:8000/docs
```

## API 端点

| 端点 | 方法 | 说明 | 认证 |
|------|------|------|------|
| `/api/v1/auth/register` | POST | 用户注册 | ❌ |
| `/api/v1/auth/login` | POST | 用户登录 | ❌ |
| `/api/v1/auth/refresh` | POST | 刷新 Token | ✅ |
| `/api/v1/user/me` | GET | 获取当前用户 | ✅ |
| `/api/v1/user/me` | PUT | 更新个人信息 | ✅ |
| `/api/v1/admin/users` | GET | 用户列表(管理员) | ✅ |
