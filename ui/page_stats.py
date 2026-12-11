# -*- coding: utf-8 -*-
"""
ui/page_stats.py —— 「统计」页面

上方三张卡片：本月支出 / 本月收入 / 本月结余。
左下：本月支出分类排行（横向条形图）。
右下：近 6 个月收支汇总表。
"""

import tkinter as tk
from datetime import datetime
from tkinter import ttk

import config as C
from database import month_bounds, month_range
from ui import widgets


class StatsPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=C.C_BG)
        self.app = app
        self.db = app.db
        self.user = app.user

        today = datetime.now()
        self.var_year = tk.StringVar(value=str(today.year))
        self.var_month = tk.StringVar(value="%02d" % today.month)

        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        wrap = tk.Frame(self, bg=C.C_BG, padx=28, pady=22)
        wrap.pack(fill="both", expand=True)

        # ---------- 标题 + 月份选择 ----------
        head = tk.Frame(wrap, bg=C.C_BG)
        head.pack(fill="x", pady=(0, 16))

        widgets.page_header(head, "统计", "按月查看收支结构和趋势").pack(side="left")

        picker = tk.Frame(head, bg=C.C_BG)
        picker.pack(side="right")
        years = [str(y) for y in range(datetime.now().year - 4, datetime.now().year + 2)]
        ttk.Combobox(picker, textvariable=self.var_year, values=years,
                     state="readonly", width=6, font=C.font(10)).pack(side="left")
        tk.Label(picker, text="年", bg=C.C_BG, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(side="left", padx=(3, 8))
        ttk.Combobox(picker, textvariable=self.var_month,
                     values=["%02d" % m for m in range(1, 13)],
                     state="readonly", width=4, font=C.font(10)).pack(side="left")
        tk.Label(picker, text="月", bg=C.C_BG, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(side="left", padx=(3, 10))
        self.var_year.trace_add("write", lambda *a: self.refresh())
        self.var_month.trace_add("write", lambda *a: self.refresh())

        # ---------- 三张汇总卡片 ----------
        cards = tk.Frame(wrap, bg=C.C_BG)
        cards.pack(fill="x")
        for i in range(3):
            cards.grid_columnconfigure(i, weight=1, uniform="card")

        self.card_expense = self._stat_card(cards, "本月支出", C.C_EXPENSE, 0)
        self.card_income = self._stat_card(cards, "本月收入", C.C_INCOME, 1)
        self.card_balance = self._stat_card(cards, "本月结余", C.C_PRIMARY, 2)

        # ---------- 下方两块 ----------
        bottom = tk.Frame(wrap, bg=C.C_BG)
        bottom.pack(fill="both", expand=True, pady=(16, 0))
        bottom.grid_columnconfigure(0, weight=3, uniform="b")
        bottom.grid_columnconfigure(1, weight=2, uniform="b")
        bottom.grid_rowconfigure(0, weight=1)

        self._build_ranking(bottom)
        self._build_trend_table(bottom)

    # ------------------------------------------------------------------
    def _stat_card(self, parent, title, color, col):
        box = widgets.card(parent)
        box.grid(row=0, column=col, sticky="nsew",
                 padx=(0, 12) if col < 2 else 0)
        inner = tk.Frame(box, bg=C.C_CARD, padx=18, pady=16)
        inner.pack(fill="both", expand=True)

        tk.Label(inner, text=title, bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10), anchor="w").pack(anchor="w")
        value_label = tk.Label(inner, text="¥0.00", bg=C.C_CARD, fg=color,
                               font=C.font(20, True), anchor="w")
        value_label.pack(anchor="w", pady=(6, 2))
        sub_label = tk.Label(inner, text="", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                             font=C.font(9), anchor="w")
        sub_label.pack(anchor="w")
        return value_label, sub_label

    # ------------------------------------------------------------------
    def _build_ranking(self, parent):
        box = widgets.card(parent)
        box.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        inner = tk.Frame(box, bg=C.C_CARD, padx=18, pady=16)
        inner.pack(fill="both", expand=True)

        head = tk.Frame(inner, bg=C.C_CARD)
        head.pack(fill="x")
        tk.Label(head, text="本月支出分类排行", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(12, True)).pack(side="left")
        self.rank_total = tk.Label(head, text="", bg=C.C_CARD,
                                   fg=C.C_TEXT_MUTED, font=C.font(9))
        self.rank_total.pack(side="right")

        self.rank_canvas = tk.Canvas(inner, bg=C.C_CARD, highlightthickness=0)
        self.rank_canvas.pack(fill="both", expand=True, pady=(10, 0))
        self.rank_canvas.bind("<Configure>", lambda e: self._draw_ranking())
        self._rank_data = []

    def _build_trend_table(self, parent):
        box = widgets.card(parent)
        box.grid(row=0, column=1, sticky="nsew")
        inner = tk.Frame(box, bg=C.C_CARD, padx=18, pady=16)
        inner.pack(fill="both", expand=True)

        tk.Label(inner, text="近 6 个月收支", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(12, True), anchor="w").pack(anchor="w", pady=(0, 10))

        self.trend_tree = ttk.Treeview(
            inner, columns=("m", "i", "e", "b"), show="headings", height=6)
        headers = (("m", "月份", 90, "w"), ("i", "收入", 90, "e"),
                   ("e", "支出", 90, "e"), ("b", "结余", 90, "e"))
        for key, title, width, anchor in headers:
            self.trend_tree.heading(key, text=title)
            self.trend_tree.column(key, width=width, anchor=anchor)
        self.trend_tree.pack(fill="both", expand=True)
        self.trend_tree.tag_configure("income", foreground=C.C_INCOME)
        self.trend_tree.tag_configure("expense", foreground=C.C_EXPENSE)

    # ------------------------------------------------------------------
    def refresh(self):
        ym = "%s-%s" % (self.var_year.get(), self.var_month.get())
        date_from, date_to = month_bounds(ym)

        summary = self.db.summary(self.user["id"], date_from, date_to)
        self.card_expense[0].configure(text=C.money(summary["expense"]))
        self.card_expense[1].configure(text="共 %d 笔记录" % summary["count"])
        self.card_income[0].configure(text=C.money(summary["income"]))
        self.card_income[1].configure(text="收入 / 支出比 %s" % self._ratio(
            summary["income"], summary["expense"]))
        self.card_balance[0].configure(
            text=C.money(summary["balance"]),
            fg=C.C_INCOME if summary["balance"] >= 0 else C.C_EXPENSE)
        self.card_balance[1].configure(
            text="收入 - 支出" if summary["balance"] >= 0 else "本月超支")

        # 分类排行
        self._rank_data = self.db.category_stats(
            self.user["id"], C.KIND_EXPENSE, date_from, date_to)
        self.rank_total.configure(text="合计 " + C.money(summary["expense"]))
        self._draw_ranking()

        # 近 6 个月表格
        self.trend_tree.delete(*self.trend_tree.get_children())
        for item in self.db.monthly_trend(self.user["id"], 6, ym):
            balance = round(item["income"] - item["expense"], 2)
            self.trend_tree.insert(
                "", "end",
                values=(item["month"][2:], C.money(item["income"]),
                        C.money(item["expense"]), C.money(balance)),
                tags=("expense" if balance < 0 else "income",),
            )

    @staticmethod
    def _ratio(income, expense):
        if expense <= 0:
            return "—"
        return "%.2f" % (income / expense)

    # ------------------------------------------------------------------
    def _draw_ranking(self):
        canvas = self.rank_canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 50:
            return

        data = self._rank_data
        if not data:
            canvas.create_text(width // 2, max(40, height // 2),
                               text="本月暂无支出记录", fill=C.C_TEXT_MUTED,
                               font=C.font(10))
            return

        total = sum(d["total"] for d in data) or 1
        top = data[:6]
        row_h = 36
        bar_x = 78
        bar_max = max(60, width - bar_x - 120)

        y = 6
        for i, item in enumerate(top):
            if y + row_h > height:
                break
            color = C.PIE_COLORS[i % len(C.PIE_COLORS)]
            canvas.create_text(0, y + 8, text=item["name"], anchor="w",
                               fill=C.C_TEXT, font=C.font(10))
            # 灰色底条 + 彩色进度条
            canvas.create_rectangle(bar_x, y + 2, bar_x + bar_max, y + 20,
                                    fill="#F1F4FA", outline="")
            w = max(4, int(bar_max * item["total"] / total))
            canvas.create_rectangle(bar_x, y + 2, bar_x + w, y + 20,
                                    fill=color, outline="")
            canvas.create_text(bar_x + bar_max + 10, y + 10,
                               text="%s  %d%%" % (C.money(item["total"]),
                                                  round(item["total"] / total * 100)),
                               anchor="w", fill=C.C_TEXT_MUTED, font=C.font(9))
            y += row_h
