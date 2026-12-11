# -*- coding: utf-8 -*-
"""
ui/theme.py —— 界面主题

tkinter 默认的控件是 Windows 95 风格，很难看。
这里基于 "clam" 主题重新配色，统一按钮、输入框、表格的样式，
让整个程序看起来是现代扁平风格。

所有颜色都来自 config.py，改主题色只需要改那一个文件。
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

import config as C


def resolve_font(root):
    """检查系统里有没有微软雅黑，没有就降级，避免中文显示成方块。"""
    families = set(tkfont.families(root))
    for name in (C.FONT_FAMILY, "Microsoft YaHei", "微软雅黑", "SimHei", "SimSun"):
        if name in families:
            C.FONT_FAMILY = name
            return name
    return C.FONT_FAMILY


def init_style(root):
    """在创建任何界面之前调用一次，设置全局样式。"""
    resolve_font(root)
    style = ttk.Style(root)
    style.theme_use("clam")

    # ---------------- 全局默认 ----------------
    style.configure(".", font=C.font(11), background=C.C_BG, foreground=C.C_TEXT)

    # ---------------- 容器 ----------------
    style.configure("TFrame", background=C.C_BG)
    style.configure("Card.TFrame", background=C.C_CARD)
    style.configure("Side.TFrame", background=C.C_SIDEBAR)

    # ---------------- 文字 ----------------
    style.configure("TLabel", background=C.C_BG, foreground=C.C_TEXT, font=C.font(11))
    style.configure("Card.TLabel", background=C.C_CARD, foreground=C.C_TEXT)
    style.configure("Title.TLabel", background=C.C_BG, foreground=C.C_TEXT, font=C.font(18, True))
    style.configure("Subtitle.TLabel", background=C.C_BG, foreground=C.C_TEXT_MUTED, font=C.font(10))
    style.configure("Muted.TLabel", background=C.C_CARD, foreground=C.C_TEXT_MUTED, font=C.font(10))
    style.configure("Side.TLabel", background=C.C_SIDEBAR, foreground=C.C_SIDEBAR_TEXT)

    # ---------------- 输入框 ----------------
    style.configure(
        "TEntry",
        padding=(10, 7),
        fieldbackground="#F8FAFD",
        bordercolor=C.C_BORDER,
        lightcolor=C.C_BORDER,
        darkcolor=C.C_BORDER,
        insertcolor=C.C_TEXT,
        foreground=C.C_TEXT,
    )
    style.map("TEntry", bordercolor=[("focus", C.C_PRIMARY)])

    style.configure(
        "TCombobox",
        padding=(8, 6),
        fieldbackground="#F8FAFD",
        background=C.C_CARD,
        bordercolor=C.C_BORDER,
        lightcolor=C.C_BORDER,
        darkcolor=C.C_BORDER,
        arrowcolor=C.C_TEXT_MUTED,
        arrowsize=14,
        foreground=C.C_TEXT,
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "#F8FAFD")],
        bordercolor=[("focus", C.C_PRIMARY)],
        selectbackground=[("readonly", "#F8FAFD")],
        selectforeground=[("readonly", C.C_TEXT)],
    )
    # 下拉列表（弹出部分）的字体
    root.option_add("*TCombobox*Listbox.font", C.font(10))
    root.option_add("*TCombobox*Listbox.background", C.C_CARD)
    root.option_add("*TCombobox*Listbox.foreground", C.C_TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", C.C_PRIMARY)
    root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")

    # ---------------- 按钮 ----------------
    style.configure(
        "TButton",
        padding=(14, 8),
        borderwidth=0,
        focusthickness=0,
        relief="flat",
        background=C.C_CARD,
        foreground=C.C_TEXT,
    )
    style.map("TButton", background=[("active", "#EDF1F8")])

    style.configure(
        "Primary.TButton",
        background=C.C_PRIMARY,
        foreground="#FFFFFF",
        padding=(16, 9),
        font=C.font(11, True),
    )
    style.map(
        "Primary.TButton",
        background=[("active", C.C_PRIMARY_DARK), ("disabled", "#A9BEF7")],
        foreground=[("disabled", "#FFFFFF")],
    )

    style.configure(
        "Ghost.TButton",
        background=C.C_CARD,
        foreground=C.C_TEXT,
        padding=(14, 8),
        borderwidth=1,
        relief="solid",
        bordercolor=C.C_BORDER,
    )
    style.map(
        "Ghost.TButton",
        background=[("active", "#F5F7FB")],
        bordercolor=[("active", C.C_PRIMARY)],
        foreground=[("active", C.C_PRIMARY)],
    )

    # ---------------- 表格 Treeview ----------------
    style.configure(
        "Treeview",
        background=C.C_CARD,
        fieldbackground=C.C_CARD,
        foreground=C.C_TEXT,
        rowheight=34,
        borderwidth=0,
        font=C.font(10),
    )
    style.map(
        "Treeview",
        background=[("selected", C.C_PRIMARY_LIGHT)],
        foreground=[("selected", C.C_TEXT)],
    )
    style.configure(
        "Treeview.Heading",
        background="#F7F9FC",
        foreground=C.C_TEXT_MUTED,
        relief="flat",
        padding=(8, 8),
        font=C.font(10, True),
    )
    style.map("Treeview.Heading", background=[("active", "#EEF2F8")])

    # ---------------- 滚动条 ----------------
    style.configure(
        "TScrollbar",
        background="#CBD3E1",
        troughcolor=C.C_CARD,
        borderwidth=0,
        arrowsize=12,
        arrowcolor=C.C_TEXT_MUTED,
    )
    style.map("TScrollbar", background=[("active", "#AEB9CC")])

    # ---------------- 分隔线 ----------------
    style.configure("TSeparator", background=C.C_BORDER)

    return style
