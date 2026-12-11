# -*- coding: utf-8 -*-
"""
ui/main_window.py —— 主窗口

左边是深色导航栏（记一笔 / 明细 / 统计 / 图表 / 分类），
右边是内容区：5 个页面叠放在同一格里，点导航时把对应的页面提到最上层。
"""

import tkinter as tk

import config as C
from ui import widgets
from ui.page_category import CategoryPage
from ui.page_chart import ChartPage
from ui.page_record import RecordPage
from ui.page_records import RecordsPage
from ui.page_stats import StatsPage

# 导航项：key 对应页面类，标题是按钮上显示的文字
NAV_ITEMS = [
    ("record", "记一笔"),
    ("records", "明细"),
    ("stats", "统计"),
    ("chart", "图表"),
    ("category", "分类"),
]


class MainWindow(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=C.C_BG)
        self.app = app
        self.db = app.db
        self.user = app.user

        self.nav_buttons = {}
        self.pages = {}

        self._build_sidebar()
        self._build_content()

        # 登录后默认停在「明细」页
        self.show_page("records")

    # ------------------------------------------------------------------
    # 左侧导航栏
    # ------------------------------------------------------------------
    def _build_sidebar(self):
        side = tk.Frame(self, bg=C.C_SIDEBAR, width=C.SIDEBAR_W)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)

        # 顶部 Logo
        logo_box = tk.Frame(side, bg=C.C_SIDEBAR)
        logo_box.pack(fill="x", padx=20, pady=(24, 0))
        canvas = tk.Canvas(logo_box, width=34, height=34, bg=C.C_SIDEBAR,
                           highlightthickness=0)
        canvas.pack(side="left")
        canvas.create_rectangle(0, 0, 34, 34, fill=C.C_PRIMARY, outline="")
        canvas.create_text(17, 17, text="账", fill="#FFFFFF", font=C.font(13, True))
        tk.Label(logo_box, text=C.APP_NAME, bg=C.C_SIDEBAR, fg="#FFFFFF",
                 font=C.font(14, True)).pack(side="left", padx=(10, 0))

        # 用户信息
        user_box = tk.Frame(side, bg="#25334F")
        user_box.pack(fill="x", padx=16, pady=(22, 6), ipady=10)
        avatar = tk.Canvas(user_box, width=38, height=38, bg="#25334F",
                           highlightthickness=0)
        avatar.pack(side="left", padx=(12, 10))
        avatar.create_oval(1, 1, 37, 37, fill=C.C_PRIMARY, outline="")
        first = self.user["username"][:1].upper()
        avatar.create_text(19, 19, text=first, fill="#FFFFFF", font=C.font(13, True))

        info = tk.Frame(user_box, bg="#25334F")
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=self.user["username"], bg="#25334F", fg="#FFFFFF",
                 font=C.font(11, True), anchor="w").pack(anchor="w")
        tk.Label(info, text="已登录", bg="#25334F", fg="#7E8CAA",
                 font=C.font(9), anchor="w").pack(anchor="w", pady=(2, 0))

        # 导航按钮
        nav_box = tk.Frame(side, bg=C.C_SIDEBAR)
        nav_box.pack(fill="x", pady=(18, 0))
        for key, text in NAV_ITEMS:
            btn = widgets.NavButton(
                nav_box, text, command=lambda k=key: self.show_page(k)
            )
            btn.pack(fill="x", pady=1)
            self.nav_buttons[key] = btn

        # 底部：退出登录 + 版本号
        bottom = tk.Frame(side, bg=C.C_SIDEBAR)
        bottom.pack(side="bottom", fill="x", padx=16, pady=18)
        logout = tk.Button(
            bottom, text="退出登录", command=self.app.logout,
            bg=C.C_SIDEBAR, fg="#A9B8D4", activebackground=C.C_SIDEBAR_HOVER,
            activeforeground="#FFFFFF", font=C.font(10), relief="flat",
            bd=0, cursor="hand2", pady=8,
        )
        logout.pack(fill="x")
        logout.bind("<Enter>", lambda e: logout.configure(bg=C.C_SIDEBAR_HOVER))
        logout.bind("<Leave>", lambda e: logout.configure(bg=C.C_SIDEBAR))
        tk.Label(bottom, text="v" + C.APP_VERSION, bg=C.C_SIDEBAR, fg="#5C6E8F",
                 font=C.font(9)).pack(pady=(12, 0))

    # ------------------------------------------------------------------
    # 右侧内容区
    # ------------------------------------------------------------------
    def _build_content(self):
        self.content = tk.Frame(self, bg=C.C_BG)
        self.content.pack(side="left", fill="both", expand=True)

        # 5 个页面放在同一格里，通过 tkraise() 切换显示
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

        page_classes = {
            "record": RecordPage,
            "records": RecordsPage,
            "stats": StatsPage,
            "chart": ChartPage,
            "category": CategoryPage,
        }
        for key, cls in page_classes.items():
            page = cls(self.content, self.app)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page

    # ------------------------------------------------------------------
    def show_page(self, key):
        """切换到指定页面，并刷新数据。"""
        for k, btn in self.nav_buttons.items():
            btn.set_active(k == key)
        page = self.pages[key]
        page.tkraise()
        page.refresh()
        self.app.current_page = key

    def refresh_all(self):
        """数据变动后（新增 / 修改 / 删除账单），刷新所有页面。"""
        for page in self.pages.values():
            try:
                page.refresh()
            except Exception:
                pass
