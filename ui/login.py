# -*- coding: utf-8 -*-
"""
ui/login.py —— 登录 / 注册窗口

左边是深蓝色的品牌介绍区（用 Canvas 画出来的），右边是登录表单。
同一个界面支持"登录"和"注册"两种模式，点底部的链接切换。
"""

import tkinter as tk
from tkinter import ttk

import config as C


def _round_rect(canvas, x1, y1, x2, y2, r, **kwargs):
    """在 Canvas 上画圆角矩形（tkinter 没有现成的圆角矩形）"""
    points = [
        x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
        x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
        x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class LoginView(tk.Frame):
    """登录界面：登录、注册共用一套表单。"""

    def __init__(self, master, auth, on_success):
        super().__init__(master, bg=C.C_CARD)
        self.auth = auth
        self.on_success = on_success
        self.mode = "login"          # login / register

        self._build_brand()
        self._build_form()

    # ------------------------------------------------------------------
    # 左侧品牌区
    # ------------------------------------------------------------------
    def _build_brand(self):
        width, height = 360, C.LOGIN_H
        canvas = tk.Canvas(self, width=width, height=height,
                           bg=C.C_SIDEBAR, highlightthickness=0)
        canvas.pack(side="left", fill="y")

        # 背景装饰：两个大圆 + 一个圆环
        canvas.create_oval(-120, -140, 200, 180, fill="#233150", outline="")
        canvas.create_oval(210, 380, 470, 640, fill="#233150", outline="")
        canvas.create_oval(250, 60, 330, 140, fill="", outline="#2F6BFF", width=2)
        canvas.create_oval(60, 440, 100, 480, fill="#2F6BFF", outline="")

        # Logo：圆角方块 + 一个"账"字
        _round_rect(canvas, 40, 46, 76, 82, 10, fill=C.C_PRIMARY, outline="")
        canvas.create_text(58, 64, text="账", fill="#FFFFFF", font=C.font(13, True))

        canvas.create_text(90, 64, text=C.APP_NAME, fill="#FFFFFF",
                           font=C.font(17, True), anchor="w")

        # 标题
        canvas.create_text(40, 150, text="每一笔，\n都算数。", fill="#FFFFFF",
                           font=C.font(26, True), anchor="nw", justify="left")
        canvas.create_text(40, 246, text=C.APP_SUBTITLE, fill="#8FA3C8",
                           font=C.font(11), anchor="w")

        # 功能点
        features = [
            "三秒记一笔，收支一目了然",
            "分类统计，看清钱花在哪里",
            "图表分析，掌握消费习惯",
        ]
        y = 320
        for item in features:
            canvas.create_oval(42, y + 6, 50, y + 14, fill=C.C_PRIMARY, outline="")
            canvas.create_text(64, y + 10, text=item, fill="#A9B8D4",
                               font=C.font(10), anchor="w")
            y += 42

        canvas.create_text(40, C.LOGIN_H - 34,
                           text="Python + tkinter + SQLite  ·  课程设计作品",
                           fill="#5C6E8F", font=C.font(9), anchor="w")

    # ------------------------------------------------------------------
    # 右侧表单
    # ------------------------------------------------------------------
    def _build_form(self):
        box = tk.Frame(self, bg=C.C_CARD, padx=56, pady=46)
        box.pack(side="left", fill="both", expand=True)

        self.title_label = tk.Label(box, text="欢迎回来", bg=C.C_CARD,
                                    fg=C.C_TEXT, font=C.font(21, True), anchor="w")
        self.title_label.pack(anchor="w")

        self.hint_label = tk.Label(box, text="登录后开始记录你的收支", bg=C.C_CARD,
                                   fg=C.C_TEXT_MUTED, font=C.font(10), anchor="w")
        self.hint_label.pack(anchor="w", pady=(6, 26))

        # ---------------- 用户名 ----------------
        tk.Label(box, text="用户名", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(10), anchor="w").pack(anchor="w")
        self.var_user = tk.StringVar()
        self.entry_user = ttk.Entry(box, textvariable=self.var_user, font=C.font(11))
        self.entry_user.pack(fill="x", pady=(6, 16), ipady=2)

        # ---------------- 密码 ----------------
        tk.Label(box, text="密码", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(10), anchor="w").pack(anchor="w")
        self.var_pwd = tk.StringVar()
        self.entry_pwd = ttk.Entry(box, textvariable=self.var_pwd, show="●", font=C.font(11))
        self.entry_pwd.pack(fill="x", pady=(6, 16), ipady=2)

        # ---------------- 确认密码（只在注册时显示） ----------------
        self.confirm_box = tk.Frame(box, bg=C.C_CARD)
        tk.Label(self.confirm_box, text="确认密码", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(10), anchor="w").pack(anchor="w")
        self.var_confirm = tk.StringVar()
        self.entry_confirm = ttk.Entry(self.confirm_box, textvariable=self.var_confirm,
                                       show="●", font=C.font(11))
        self.entry_confirm.pack(fill="x", pady=(6, 0), ipady=2)

        # ---------------- 错误提示 ----------------
        self.error_label = tk.Label(box, text="", bg=C.C_CARD, fg=C.C_DANGER,
                                    font=C.font(10), anchor="w", justify="left",
                                    wraplength=380)
        self.error_label.pack(anchor="w", pady=(10, 0))

        # ---------------- 提交按钮 ----------------
        self.btn_submit = tk.Button(
            box, text="登 录", command=self.submit,
            bg=C.C_PRIMARY, fg="#FFFFFF", activebackground=C.C_PRIMARY_DARK,
            activeforeground="#FFFFFF", font=C.font(12, True),
            relief="flat", bd=0, cursor="hand2", pady=11,
        )
        self.btn_submit.pack(fill="x", pady=(8, 0))
        self.btn_submit.bind("<Enter>", lambda e: self.btn_submit.configure(bg=C.C_PRIMARY_DARK))
        self.btn_submit.bind("<Leave>", lambda e: self.btn_submit.configure(bg=C.C_PRIMARY))

        # ---------------- 切换登录 / 注册 ----------------
        switch = tk.Frame(box, bg=C.C_CARD)
        switch.pack(anchor="w", pady=(18, 0))
        self.switch_hint = tk.Label(switch, text="还没有账号？", bg=C.C_CARD,
                                    fg=C.C_TEXT_MUTED, font=C.font(10))
        self.switch_hint.pack(side="left")
        self.switch_link = tk.Label(switch, text="立即注册", bg=C.C_CARD,
                                    fg=C.C_PRIMARY, font=C.font(10, True),
                                    cursor="hand2")
        self.switch_link.pack(side="left", padx=(2, 0))
        self.switch_link.bind("<Button-1>", lambda e: self.toggle_mode())

        # 回车键直接提交
        for widget in (self.entry_user, self.entry_pwd, self.entry_confirm):
            widget.bind("<Return>", lambda e: self.submit())

        self.entry_user.focus_set()

    # ------------------------------------------------------------------
    def toggle_mode(self):
        """在"登录"和"注册"之间切换。"""
        if self.mode == "login":
            self.mode = "register"
            self.title_label.configure(text="创建新账号")
            self.hint_label.configure(text="注册后会自动登录，开始记账")
            self.btn_submit.configure(text="注 册")
            # 把"确认密码"放到密码框下面
            self.confirm_box.pack_forget()
            self.confirm_box.pack(fill="x", pady=(0, 0), after=self.entry_pwd)
            self.switch_hint.configure(text="已经有账号？")
            self.switch_link.configure(text="返回登录")
        else:
            self.mode = "login"
            self.title_label.configure(text="欢迎回来")
            self.hint_label.configure(text="登录后开始记录你的收支")
            self.btn_submit.configure(text="登 录")
            self.confirm_box.pack_forget()
            self.switch_hint.configure(text="还没有账号？")
            self.switch_link.configure(text="立即注册")
        self.error_label.configure(text="")
        self.entry_user.focus_set()

    # ------------------------------------------------------------------
    def submit(self):
        username = self.var_user.get()
        password = self.var_pwd.get()
        self.error_label.configure(text="")
        try:
            if self.mode == "register":
                user = self.auth.register(username, password, self.var_confirm.get())
            else:
                user = self.auth.login(username, password)
        except ValueError as exc:
            self.error_label.configure(text=str(exc))
            return
        self.on_success(user)
