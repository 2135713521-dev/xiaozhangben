# -*- coding: utf-8 -*-
"""
auth.py —— 业务层（账号注册 / 登录）

密码不保存明文！保存的是 "随机盐 + PBKDF2 哈希"：
    users.salt     随机生成的 16 字节盐（十六进制字符串）
    users.pwd_hash PBKDF2-SHA256 计算 12 万次得到的哈希（十六进制字符串）
这样即使数据库文件被别人拿到，也反推不出原始密码。
"""

import hashlib
import re
import secrets

# PBKDF2 迭代次数：次数越多越安全，但注册/登录会稍慢。12 万次约 0.05 秒。
ITERATIONS = 120_000


def hash_password(password, salt_hex=None):
    """计算密码哈希。返回 (哈希值, 盐)。不传盐就随机生成一个。"""
    if salt_hex is None:
        salt_hex = secrets.token_hex(16)          # 16 字节 -> 32 位十六进制
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt_hex),
        ITERATIONS,
    )
    return digest.hex(), salt_hex


class AuthService:
    """账号服务：注册、登录。出错时抛 ValueError，界面层捕获后显示提示。"""

    def __init__(self, db):
        self.db = db

    # ------------------------------------------------------------------
    def register(self, username, password, confirm):
        """注册新用户，成功返回用户信息（dict）。"""
        username = username.strip()

        # 1. 校验用户名
        if not (2 <= len(username) <= 16):
            raise ValueError("用户名长度需要 2~16 个字符")
        if re.search(r"\s", username):
            raise ValueError("用户名不能包含空格")

        # 2. 校验密码
        if len(password) < 6:
            raise ValueError("密码至少 6 位")
        if password != confirm:
            raise ValueError("两次输入的密码不一致")

        # 3. 用户名不能重复
        if self.db.get_user(username):
            raise ValueError("用户名「%s」已被注册，换一个吧" % username)

        # 4. 写入数据库
        pwd_hash, salt = hash_password(password)
        user_id = self.db.create_user(username, pwd_hash, salt)
        return self.db.get_user_by_id(user_id)

    # ------------------------------------------------------------------
    def login(self, username, password):
        """登录校验，成功返回用户信息（dict）。"""
        username = username.strip()
        if not username:
            raise ValueError("请输入用户名")
        if not password:
            raise ValueError("请输入密码")

        user = self.db.get_user(username)
        if not user:
            raise ValueError("用户名不存在，请先注册")

        pwd_hash, _ = hash_password(password, user["salt"])
        # compare_digest 使用恒定时间比较，防止通过响应时间猜密码
        if not secrets.compare_digest(pwd_hash, user["pwd_hash"]):
            raise ValueError("密码错误，请重新输入")

        return user
