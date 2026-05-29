# Models — 数据库模型

## 用途

定义 SQLAlchemy ORM 模型，映射到数据库表。

## 文件列表

| 文件 | 说明 |
|------|------|
| __init__.py | 包初始化，导出所有模型 |
| user.py | User 用户模型 |

## 当前模型

### User (用户)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer (PK) | 主键，自增 |
| username | String(50) | 用户名，唯一 |
| email | String(120) | 邮箱，唯一 |
| hashed_password | String(255) | Bcrypt 哈希密码 |
| role | String(20) | 角色：user/admin |
| is_active | Boolean | 是否激活 |
| is_verified | Boolean | 是否验证邮箱 |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |

## 扩展

新增模型时：
1. 在 models/ 下新建文件
2. 在 __init__.py 中导入
3. 运行 Alembic 迁移
