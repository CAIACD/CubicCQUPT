# CubicCQUPT (方块重邮)

> Minecraft 服务器「方块重邮」地图展示网站

## 走进方块重邮

「方块重邮」是一个基于 Minecraft 的**重庆邮电大学校园重建项目**，以 1:1 比例还原重邮校园
—— 从校门到教学楼，从宿舍到运动场，每一处细节都由建造者逐块搭建。

- **网站主页**：<https://www.cquptmc.cyou/>
- **还原过程片段**：<https://www.bilibili.com/video/BV1yeuQ6VEht/>

> [!IMPORTANT]
> **关于 AI 的说明**
>
> 方块重邮的建筑还原过程**全程未使用 AI**。所有建筑均由建造者人工对照实景照片
> 逐块搭建，没有使用 AI 生成模型、AI 生成贴图，也没有使用 AI 自动化建造工具。

![方块重邮校园全景](docs/images/aerial.webp)

### 建筑掠影

| 信科大厦 | 校园跑 |
| :---: | :---: |
| ![](docs/images/xinke-tower.webp) | ![](docs/images/campus-run.webp) |

| 堕落街商铺 | 346 路公交车 |
| :---: | :---: |
| ![](docs/images/duoluo-street.webp) | ![](docs/images/bus-346.webp) |

| 2215 教室 | 节日活动 |
| :---: | :---: |
| ![](docs/images/classroom-2215.webp) | ![](docs/images/festival-night.webp) |

| 邮宝手办 | 生存联机 |
| :---: | :---: |
| ![](docs/images/youbao-figure.webp) | ![](docs/images/survival-room.webp) |

### 致谢

感谢每一位为方块重邮付出时间与心血的人。

| 玩家名 | 分工 |
| --- | --- |
| <img src="docs/images/builder-avatar.jpg" width="40" height="40" alt="HHHHFUR"> **HHHHFUR**<br>[B 站 @迁客骚夫](https://space.bilibili.com/647636384) | 方块重邮建造者 —— 校园内近乎全部建筑的搭建与还原 |
| **GarbageOoze** | 服务器及网站搭建者、维护者 |

### 加入服务器

目前我们还没有想好以什么方式对外公开服务器

如果你对项目感兴趣，欢迎直接发邮件：**caiacd@163.com**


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

## 安全

部署前请阅读 [SECURITY.md](SECURITY.md)，其中说明了必做的配置项
（`SECRET_KEY`、`ADMIN_PASSWORD`）与漏洞报告方式。

```bash
cp backend/.env.example backend/.env
# 生成密钥： openssl rand -hex 32
```

## License

[MIT](LICENSE) © 2026 CubicCQUPT (方块重邮) contributors
