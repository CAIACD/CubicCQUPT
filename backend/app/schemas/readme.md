# Schemas — Pydantic 数据模型

## 用途

定义 API 请求/响应的数据格式，使用 Pydantic v2 进行数据验证。

## 文件列表

| 文件 | 说明 |
|------|------|
| __init__.py | 包初始化 |
| auth.py | 认证相关 (LoginRequest, RegisterRequest, TokenResponse) |
| user.py | 用户相关 (UserOut, UserUpdate, UserList) |

## 命名规范

- `*Request` — 请求体
- `*Response` — 响应体
- `*Out` — 输出模型
- `*Update` — 更新模型
- `*List` — 列表模型

## 注意事项

- `from_attributes = True` 允许从 ORM 模型转换
- 使用 `EmailStr` 需要安装 `pydantic[email]` 或 `email-validator`
