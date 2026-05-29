# Routers — API 路由模块

## 用途

定义 FastAPI 路由端点，按功能模块分组。

## 文件列表

| 文件 | 说明 |
|------|------|
| __init__.py | 包初始化 |
| auth.py | /api/v1/auth/* — 注册、登录、刷新 Token |
| user.py | /api/v1/user/* — 个人信息获取与更新 |
| admin.py | /api/v1/admin/* — 管理员后台（用户管理、数据导出） |

## 设计原则

- 路由层负责 HTTP 请求/响应处理
- 调用 services 层执行业务逻辑
- 使用依赖注入处理认证和权限
- 路由函数保持简洁
