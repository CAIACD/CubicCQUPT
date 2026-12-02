#!/usr/bin/env python3
# ============================================================
# CubicCQUPT Backend — 容器入口
# 以 root 启动 → 修正挂载卷属主 → 降权到 appuser → exec 目标进程
#
# 不依赖 gosu/su-exec，纯 Python 标准库实现，
# 避免在构建期 apt-get 安装额外包（镜像更小、构建更稳）。
# ============================================================

import os
import pwd
import sys

RUN_AS = "appuser"
DATA_DIRS = ("/app/data", "/app/uploads")


def chown_tree(path: str, uid: int, gid: int) -> None:
    for root, dirs, files in os.walk(path):
        try:
            os.chown(root, uid, gid)
        except OSError:
            pass
        for name in dirs + files:
            try:
                os.chown(os.path.join(root, name), uid, gid)
            except OSError:
                pass


def main() -> None:
    if os.geteuid() == 0:
        try:
            ent = pwd.getpwnam(RUN_AS)
        except KeyError:
            print(f"[entrypoint] 警告：用户 {RUN_AS} 不存在，继续以 root 运行", file=sys.stderr)
        else:
            for d in DATA_DIRS:
                try:
                    os.makedirs(d, exist_ok=True)
                    chown_tree(d, ent.pw_uid, ent.pw_gid)
                except OSError as exc:
                    print(f"[entrypoint] chown {d} 失败: {exc}", file=sys.stderr)
            os.setgroups([])
            os.setgid(ent.pw_gid)
            os.setuid(ent.pw_uid)
            print(f"[entrypoint] 已降权到 {RUN_AS} (uid={ent.pw_uid})", flush=True)

    os.execvp(sys.argv[1], sys.argv[1:])


if __name__ == "__main__":
    main()
