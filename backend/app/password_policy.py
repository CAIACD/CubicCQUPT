# ============================================================
# CubicCQUPT Backend — 密码强度策略
# 独立模块以避免 schema 之间的循环导入
# ============================================================

import re

# 常见弱密码（小写比较）。不追求完备，只挡住最典型的「秒破」密码。
_WEAK_PASSWORDS = {
    "123456", "1234567", "12345678", "123456789", "1234567890",
    "password", "password1", "password123", "passw0rd",
    "admin", "admin123", "admin888", "administrator",
    "qwerty", "qwerty123", "abc123", "abcdef", "111111", "000000",
    "iloveyou", "letmein", "welcome", "monkey", "dragon",
    "woaini", "woaini1314", "5201314", "a123456", "q123456",
    "cubiccq", "cubiccqupt", "mc123456", "minecraft",
}

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128


def validate_password_strength(v: str) -> str:
    """密码强度校验：长度 + 字符种类 + 弱密码黑名单"""
    if len(v) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"密码至少 {MIN_PASSWORD_LENGTH} 位")
    if len(v) > MAX_PASSWORD_LENGTH:
        raise ValueError(f"密码最长 {MAX_PASSWORD_LENGTH} 位")
    if v.strip().lower() in _WEAK_PASSWORDS:
        raise ValueError("该密码过于常见，请更换")
    # 要求至少包含两类字符（字母/数字/符号）
    classes = 0
    if re.search(r"[A-Za-z]", v):
        classes += 1
    if re.search(r"[0-9]", v):
        classes += 1
    if re.search(r"[^A-Za-z0-9]", v):
        classes += 1
    if classes < 2:
        raise ValueError("密码需至少包含字母、数字、符号中的两类")
    # 全部为同一字符（如 aaaaaaaa）也拒绝
    if len(set(v)) == 1:
        raise ValueError("密码不能是单一重复字符")
    return v
