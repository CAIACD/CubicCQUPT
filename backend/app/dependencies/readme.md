# Dependencies — 依赖注入

## 用途

FastAPI 依赖注入模块，提供认证和权限相关的可复用依赖。

## 文件列表

| 文件 | 说明 |
|------|------|
| __init__.py | 包初始化 |
| auth_deps.py | 认证依赖：get_current_user, get_admin_user |

## 使用示例

```python
@app.get("/me")
async def read_me(user: User = Depends(get_current_user)):
    return user

@app.get("/admin/users")
async def list_users(admin: User = Depends(get_admin_user)):
    ...
```
