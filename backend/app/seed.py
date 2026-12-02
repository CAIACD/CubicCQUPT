# ============================================================
# CubicCQUPT Backend — 种子数据脚本
# 管理员账号 + 关于页面内容
# ============================================================

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User
from app.models.about import AboutContent
from app.services.auth_service import hash_password

import os
import secrets
import string


def _generate_password(length: int = 20) -> str:
    """生成随机强密码（仅在未提供 ADMIN_PASSWORD 时使用）"""
    alphabet = string.ascii_letters + string.digits + "!@#%^&*-_=+"
    return "".join(secrets.choice(alphabet) for _ in range(length))


# 默认管理员配置（可通过环境变量覆盖）
DEFAULT_ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
# 安全要求：不再回落到 admin123 这类公开的默认密码。
# 未显式提供 ADMIN_PASSWORD 时生成一次性随机密码并打印到日志，
# 部署者只能从首次启动日志里取到它。
_ENV_ADMIN_PASSWORD = (os.getenv("ADMIN_PASSWORD") or "").strip() or None
DEFAULT_ADMIN_PASSWORD = _ENV_ADMIN_PASSWORD or _generate_password()
DEFAULT_ADMIN_PASSWORD_IS_GENERATED = _ENV_ADMIN_PASSWORD is None
DEFAULT_ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@cubiccq.com")
DEFAULT_ADMIN_ROLE = "admin"



def seed_admin_user():
    """
    创建默认管理员用户（如果不存在）
    - 仅在表为空时创建，避免重复
    - 可在启动时安全调用
    """
    from app.database import engine, Base

    # 确保表已创建
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        # 检查是否已有管理员用户
        existing_admin = db.query(User).filter(User.username == DEFAULT_ADMIN_USERNAME).first()
        if existing_admin:
            return  # 管理员已存在，跳过

        # 检查是否已有任何管理员
        any_admin = db.query(User).filter(User.role == DEFAULT_ADMIN_ROLE).first()
        if any_admin:
            return  # 已有其他管理员，跳过

        # 创建默认管理员
        admin = User(
            username=DEFAULT_ADMIN_USERNAME,
            email=DEFAULT_ADMIN_EMAIL,
            hashed_password=hash_password(DEFAULT_ADMIN_PASSWORD),
            role=DEFAULT_ADMIN_ROLE,
            is_active=True,
            is_verified=True,
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print(f"[Seed] 默认管理员用户已创建: {admin.username} (ID: {admin.id})")
        if DEFAULT_ADMIN_PASSWORD_IS_GENERATED:
            print("=" * 64)
            print("[Seed] 未设置 ADMIN_PASSWORD，已生成一次性随机密码：")
            print(f"[Seed]     {DEFAULT_ADMIN_PASSWORD}")
            print("[Seed] 请立即登录后台修改密码；此密码只显示这一次。")
            print("=" * 64)
    except Exception as e:
        db.rollback()
        print(f"[Seed] 创建管理员用户失败: {e}")
    finally:
        db.close()


def seed_about_content():
    """
    创建默认关于页面内容（如果不存在）
    预填现有的项目信息和鸣谢
    """
    from app.database import engine, Base

    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        existing = db.query(AboutContent).first()
        if existing:
            return  # 已存在，跳过

        overview = (
            '<h2>项目介绍</h2>'
            '<p>「方块重邮」是一个基于 Minecraft 的重庆邮电大学校园重建项目。'
            '我们使用方块重现了重邮校园的一草一木，让你在虚拟世界中漫步母校。</p>'
            '<p>项目以 1:1 比例还原重邮校园，从校门到教学楼，从宿舍到运动场，'
            '每一个细节都精心打造。无论你身在何处，都能通过方块重回校园时光。</p>'
            '<p>QQ交流群：<a href="https://qm.qq.com/q/YOUR_GROUP_LINK" target="_blank" '
            'rel="noopener noreferrer" style="color: #3b82f6;">534615640</a></p>'
            '<p>快加入QQ群，一起来服务器游玩吧！</p>'
        )

        credits = (
            '['
            '{"name":"HHHHFUR","role":"方块重邮建造者","desc":"B站UID：647636384"},'
            '{"name":"GarbageOoze","role":"服务器及网站搭建者、维护者","desc":""},'
            '{"name":"云鱼","role":"一条云上的鱼，网站的日常运维","desc":""},'
            '{"name":"小鲨鱼","role":"云鱼的姐姐，服务器的日常运维","desc":""}'
            ']'
        )

        about = AboutContent(
            overview=overview,
            credits=credits,
        )
        db.add(about)
        db.commit()
        db.refresh(about)
        print(f"[Seed] 默认关于页面内容已创建 (ID: {about.id})")
    except Exception as e:
        db.rollback()
        print(f"[Seed] 创建关于页面内容失败: {e}")
    finally:
        db.close()


# 一键运行所有种子数据
def seed_all():
    seed_admin_user()
    seed_about_content()
