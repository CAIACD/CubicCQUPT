# CubicCQUPT — 生产部署文件

此目录存放生产部署所需配置文件的副本。

## 使用方式

```bash
# 1. 从项目根目录运行部署脚本
cd ..
chmod +x setup.sh
./setup.sh
```

## 文件说明

| 文件 | 用途 |
|------|------|
| `setup.sh` | 交互式部署脚本（引导填域名/密码/密钥） |
| `docker-compose.prod.yml` | 生产 Docker Compose 编排 |
| `backend.Dockerfile` | 后端容器构建 |
| `frontend.Dockerfile` | 前端多阶段构建（build → nginx） |
| `nginx.conf` | 生产 Nginx 配置 |
| `backend.dockerignore` | Docker 构建排除规则 |

## 注意事项

- 部署前需确保已安装 Docker + Docker Compose
- 首次部署需开放端口 80（http）
- 部署后建议配 HTTPS（见 setup.sh 末尾的 certbot 命令）
