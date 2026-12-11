# -*- coding: utf-8 -*-
"""
ui/widgets.py —— 通用界面组件

把界面里反复出现的小零件封装好：
    卡片 card()、按钮 button()、导航按钮 NavButton、
    轻提示 Toast、日期选择器 DatePicker、弹窗基类 ModalDialog。
"""

import calendar
import tkinter as tk
from datetime import datetime
from tkinter import ttk

import config as C


# ======================================================================
# 基础部件
# ======================================================================
def card(parent, **kw):
    """白色卡片容器（1 像素浅灰边框，圆角做不了但视觉上更整齐）"""
    return tk.Frame(
        parent,
        bg=C.C_CARD,
        highlightbackground=C.C_BORDER,
        highlightthickness=1,
        bd=0,
        **kw
    )


def button(parent, text, command=None, kind="primary", width=None,
           font_size=11, padx=18, pady=8, bg=None):
    """
    自定义按钮（用 tk.Button 而不是 ttk.Button，方便控制圆润的配色和悬停效果）
    kind: primary 主按钮 / ghost 次按钮 / danger 危险按钮 / soft 浅色按钮
    """
    styles = {
        "primary": (C.C_PRIMARY, "#FFFFFF", C.C_PRIMARY_DARK),
        "ghost":   (C.C_CARD, C.C_TEXT, "#F0F3F9"),
        "danger":  ("#FDECEC", C.C_DANGER, "#FBDCDC"),
        "soft":    (C.C_PRIMARY_LIGHT, C.C_PRIMARY, "#DCE6FF"),
    }
    normal_bg, fg, hover_bg = styles.get(kind, styles["primary"])
    if bg:
        normal_bg = bg

    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=normal_bg,
        fg=fg,
        activebackground=hover_bg,
        activeforeground=fg,
        font=C.font(font_size, kind == "primary"),
        relief="flat",
        bd=0,
        highlightthickness=0,
        cursor="hand2",
        padx=padx,
        pady=pady,
    )
    if width:
        btn.configure(width=width)
    # 鼠标移入 / 移出时换背景色
    btn.bind("<Enter>", lambda e: btn.configure(bg=hover_bg))
    btn.bind("<Leave>", lambda e: btn.configure(bg=normal_bg))
    return btn


def hline(parent, pady=0):
    """一条浅灰色分割线"""
    return tk.Frame(parent, bg=C.C_BORDER, height=1)


def page_header(parent, title, subtitle=None):
    """每个页面顶部的标题区，返回容器"""
    box = tk.Frame(parent, bg=C.C_BG)
    tk.Label(box, text=title, bg=C.C_BG, fg=C.C_TEXT,
             font=C.font(18, True)).pack(anchor="w")
    if subtitle:
        tk.Label(box, text=subtitle, bg=C.C_BG, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(anchor="w", pady=(4, 0))
    return box


# ======================================================================
# 左侧导航按钮
# ======================================================================
class NavButton(tk.Frame):
    """左侧导航栏里的一个菜单项，选中时左侧出现蓝色竖条。"""

    def __init__(self, master, text, command):
        super().__init__(master, bg=C.C_SIDEBAR, cursor="hand2")
        self.command = command
        self.active = False

        self.accent = tk.Frame(self, bg=C.C_SIDEBAR, width=3)
        self.accent.pack(side="left", fill="y")

        self.label = tk.Label(
            self, text=text, bg=C.C_SIDEBAR, fg=C.C_SIDEBAR_TEXT,
            font=C.font(11), anchor="w", padx=15, pady=11, cursor="hand2",
        )
        self.label.pack(side="left", fill="both", expand=True)

        for w in (self, self.label):
            w.bind("<Button-1>", self._on_click)
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)

    def _on_click(self, _event=None):
        self.command()

    def _on_enter(self, _event=None):
        if not self.active:
            self.configure(bg=C.C_SIDEBAR_HOVER)
            self.label.configure(bg=C.C_SIDEBAR_HOVER)

    def _on_leave(self, _event=None):
        if not self.active:
            self.configure(bg=C.C_SIDEBAR)
            self.label.configure(bg=C.C_SIDEBAR)

    def set_active(self, active):
        self.active = active
        bg = C.C_SIDEBAR_HOVER if active else C.C_SIDEBAR
        self.configure(bg=bg)
        self.label.configure(bg=bg, fg="#FFFFFF" if active else C.C_SIDEBAR_TEXT,
                             font=C.font(11, True) if active else C.font(11))
        self.accent.configure(bg=C.C_PRIMARY if active else C.C_SIDEBAR)


# ======================================================================
# 轻提示（保存成功之类的短消息，2 秒自动消失）
# ======================================================================
# ======================================================================
# 日期选择器：年 / 月 / 日 三个下拉框
# ======================================================================
class DatePicker(tk.Frame):
    def __init__(self, master, bg=C.C_CARD, initial=None, years_back=8):
        super().__init__(master, bg=bg)
        today = datetime.now()
        self.years = [str(y) for y in range(today.year - years_back, today.year + 2)]

        self.var_y = tk.StringVar()
        self.var_m = tk.StringVar()
        self.var_d = tk.StringVar()

        mk = dict(width=4, state="readonly", font=C.font(10))
        self.cb_y = ttk.Combobox(self, textvariable=self.var_y, values=self.years, **{**mk, "width": 5})
        self.cb_y.pack(side="left")
        tk.Label(self, text="年", bg=bg, fg=C.C_TEXT_MUTED, font=C.font(10)).pack(side="left", padx=(2, 6))

        self.cb_m = ttk.Combobox(self, textvariable=self.var_m,
                                 values=[str(m) for m in range(1, 13)], **mk)
        self.cb_m.pack(side="left")
        tk.Label(self, text="月", bg=bg, fg=C.C_TEXT_MUTED, font=C.font(10)).pack(side="left", padx=(2, 6))

        self.cb_d = ttk.Combobox(self, textvariable=self.var_d, values=[], **mk)
        self.cb_d.pack(side="left")
        tk.Label(self, text="日", bg=bg, fg=C.C_TEXT_MUTED, font=C.font(10)).pack(side="left", padx=(2, 0))

        self.cb_y.bind("<<ComboboxSelected>>", self._on_change)
        self.cb_m.bind("<<ComboboxSelected>>", self._on_change)

        self.set_date(initial or today.strftime("%Y-%m-%d"))

    def _sync_days(self):
        """根据年、月调整日列表，避免出现 2 月 30 日这种日期。"""
        try:
            year = int(self.var_y.get())
            month = int(self.var_m.get())
        except ValueError:
            year, month = datetime.now().year, datetime.now().month
        days = calendar.monthrange(year, month)[1]
        self.cb_d.configure(values=[str(d) for d in range(1, days + 1)])
        if self.var_d.get() and int(self.var_d.get()) > days:
            self.var_d.set(str(days))

    def _on_change(self, _event=None):
        self._sync_days()

    def set_date(self, date_str):
        """date_str 形如 2026-12-09"""
        try:
            y, m, d = date_str.split("-")
        except (ValueError, AttributeError):
            today = datetime.now()
            y, m, d = str(today.year), str(today.month), str(today.day)
        self.var_y.set(str(int(y)))
        self.var_m.set(str(int(m)))
        self._sync_days()
        self.var_d.set(str(int(d)))

    def get_date(self):
        """返回 YYYY-MM-DD 格式字符串"""
        return "%04d-%02d-%02d" % (
            int(self.var_y.get()), int(self.var_m.get()), int(self.var_d.get())
        )


# ======================================================================
# 弹窗基类
# ======================================================================
class ModalDialog(tk.Toplevel):
    """模态对话框：打开时主窗口不能操作，按 Esc 可关闭。"""

    def __init__(self, parent, title, width=440, height=320):
        super().__init__(parent)
        self.withdraw()              # 先隐藏，等布局好再显示，避免闪烁
        self.title(title)
        self.configure(bg=C.C_CARD)
        self.resizable(False, False)
        self.transient(parent.winfo_toplevel())
        self.grab_set()

        # 居中到父窗口
        parent.update_idletasks()
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        x = px + max(0, (pw - width) // 2)
        y = py + max(0, (ph - height) // 3)
        self.geometry("%dx%d+%d+%d" % (width, height, x, y))

        self.deiconify()
        self.focus_set()
        self.bind("<Escape>", lambda e: self.destroy())
