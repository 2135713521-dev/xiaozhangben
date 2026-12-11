# -*- coding: utf-8 -*-
"""
ui/page_chart.py —— 「图表」页面

左边：本月支出构成（圆环饼图，中间显示总支出）
右边：近 6 个月收入 / 支出对比（双色柱状图）

图表全部用 tkinter 的 Canvas 手绘，不依赖 matplotlib，
所以换任何一台装了 Python 的电脑都能直接跑。
"""

import tkinter as tk
from datetime import datetime
from tkinter import ttk

import config as C
from database import month_bounds
from ui import widgets


class ChartPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=C.C_BG)
        self.app = app
        self.db = app.db
        self.user = app.user

        today = datetime.now()
        self.var_year = tk.StringVar(value=str(today.year))
        self.var_month = tk.StringVar(value="%02d" % today.month)

        self._pie_data = []
        self._trend_data = []

        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        wrap = tk.Frame(self, bg=C.C_BG, padx=28, pady=22)
        wrap.pack(fill="both", expand=True)

        head = tk.Frame(wrap, bg=C.C_BG)
        head.pack(fill="x", pady=(0, 16))
        widgets.page_header(head, "图表", "一眼看出钱花在哪、最近趋势如何").pack(side="left")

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

        body = tk.Frame(wrap, bg=C.C_BG)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=1, uniform="chart")
        body.grid_columnconfigure(1, weight=1, uniform="chart")
        body.grid_rowconfigure(0, weight=1)

        # ---------- 左：饼图 ----------
        left = widgets.card(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        left_inner = tk.Frame(left, bg=C.C_CARD, padx=18, pady=16)
        left_inner.pack(fill="both", expand=True)

        tk.Label(left_inner, text="本月支出构成", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(12, True), anchor="w").pack(anchor="w")
        self.pie_sub = tk.Label(left_inner, text="", bg=C.C_CARD,
                                fg=C.C_TEXT_MUTED, font=C.font(9), anchor="w")
        self.pie_sub.pack(anchor="w", pady=(2, 0))

        self.pie_canvas = tk.Canvas(left_inner, bg=C.C_CARD, highlightthickness=0)
        self.pie_canvas.pack(fill="both", expand=True, pady=(8, 0))
        self.pie_canvas.bind("<Configure>", lambda e: self._draw_pie())

        self.legend = tk.Frame(left_inner, bg=C.C_CARD)
        self.legend.pack(fill="x", pady=(6, 0))

        # ---------- 右：柱状图 ----------
        right = widgets.card(body)
        right.grid(row=0, column=1, sticky="nsew")
        right_inner = tk.Frame(right, bg=C.C_CARD, padx=18, pady=16)
        right_inner.pack(fill="both", expand=True)

        title_row = tk.Frame(right_inner, bg=C.C_CARD)
        title_row.pack(fill="x")
        tk.Label(title_row, text="近 6 个月收支", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(12, True)).pack(side="left")
        self._legend_dot(title_row, C.C_INCOME, "收入")
        self._legend_dot(title_row, C.C_EXPENSE, "支出")

        self.bar_canvas = tk.Canvas(right_inner, bg=C.C_CARD, highlightthickness=0)
        self.bar_canvas.pack(fill="both", expand=True, pady=(8, 0))
        self.bar_canvas.bind("<Configure>", lambda e: self._draw_bars())

    @staticmethod
    def _legend_dot(parent, color, text):
        # 注意 pack(side="right") 的先后顺序：先 pack 的靠最右，
        # 所以要先放文字、再放圆点，显示出来才是「● 收入」。
        tk.Label(parent, text=text, bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(9)).pack(side="right")
        dot = tk.Canvas(parent, width=10, height=10, bg=C.C_CARD, highlightthickness=0)
        dot.create_oval(1, 1, 9, 9, fill=color, outline="")
        dot.pack(side="right", padx=(10, 4))

    # ------------------------------------------------------------------
    def refresh(self):
        ym = "%s-%s" % (self.var_year.get(), self.var_month.get())
        date_from, date_to = month_bounds(ym)

        self._pie_data = self.db.category_stats(
            self.user["id"], C.KIND_EXPENSE, date_from, date_to)
        summary = self.db.summary(self.user["id"], date_from, date_to)
        self._pie_total = summary["expense"]
        self.pie_sub.configure(text="%s  合计 %s" % (ym, C.money(self._pie_total)))

        self._trend_data = self.db.monthly_trend(self.user["id"], 6, ym)

        self._rebuild_legend()
        self._draw_pie()
        self._draw_bars()

    # ------------------------------------------------------------------
    def _rebuild_legend(self):
        for child in self.legend.winfo_children():
            child.destroy()
        if not self._pie_data:
            return
        total = self._pie_total or 1
        # 两列布局
        for i, item in enumerate(self._pie_data[:8]):
            row, col = divmod(i, 2)
            cell = tk.Frame(self.legend, bg=C.C_CARD)
            cell.grid(row=row, column=col, sticky="w", padx=(0, 14), pady=2)
            dot = tk.Canvas(cell, width=9, height=9, bg=C.C_CARD, highlightthickness=0)
            dot.create_oval(0, 0, 9, 9, fill=C.PIE_COLORS[i % len(C.PIE_COLORS)],
                            outline="")
            dot.pack(side="left")
            tk.Label(cell, text="%s  %d%%" % (item["name"],
                                              round(item["total"] / total * 100)),
                     bg=C.C_CARD, fg=C.C_TEXT_MUTED, font=C.font(9)).pack(
                side="left", padx=(5, 0))
        self.legend.grid_columnconfigure(0, weight=1)
        self.legend.grid_columnconfigure(1, weight=1)

    # ------------------------------------------------------------------
    def _draw_pie(self):
        canvas = self.pie_canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 60 or height < 60:
            return

        data = self._pie_data
        total = sum(d["total"] for d in data)
        if not data or total <= 0:
            canvas.create_text(width / 2, height / 2, text="本月暂无支出记录",
                               fill=C.C_TEXT_MUTED, font=C.font(10))
            return

        cx, cy = width / 2, height / 2
        radius = min(width, height) / 2 - 10
        if radius < 30:
            return
        x1, y1 = cx - radius, cy - radius
        x2, y2 = cx + radius, cy + radius

        # start 从 90 度（正上方）开始，顺时针画（extent 为负）
        start = 90.0
        for i, item in enumerate(data):
            extent = -360.0 * item["total"] / total
            color = C.PIE_COLORS[i % len(C.PIE_COLORS)]
            canvas.create_arc(x1, y1, x2, y2, start=start, extent=extent,
                              fill=color, outline="#FFFFFF", width=2)
            start += extent

        # 中间挖白，形成圆环（甜甜圈图），再写总支出
        hole = radius * 0.56
        canvas.create_oval(cx - hole, cy - hole, cx + hole, cy + hole,
                           fill=C.C_CARD, outline="")
        canvas.create_text(cx, cy - 10, text="总支出", fill=C.C_TEXT_MUTED,
                           font=C.font(9))
        canvas.create_text(cx, cy + 10, text=C.money(total), fill=C.C_TEXT,
                           font=C.font(13, True))

    # ------------------------------------------------------------------
    def _draw_bars(self):
        canvas = self.bar_canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 80 or height < 80:
            return

        data = self._trend_data
        if not data:
            canvas.create_text(width / 2, height / 2, text="暂无数据",
                               fill=C.C_TEXT_MUTED, font=C.font(10))
            return

        # 图表区域
        left_margin, right_margin = 8, 12
        top_margin, bottom_margin = 16, 34
        plot_w = width - left_margin - right_margin
        plot_h = height - top_margin - bottom_margin
        base_y = top_margin + plot_h

        max_value = max(max(d["income"], d["expense"]) for d in data)
        if max_value <= 0:
            max_value = 1

        # 横向网格线 + 刻度
        for i in range(4):
            y = base_y - plot_h * i / 3
            canvas.create_line(left_margin, y, width - right_margin, y,
                               fill="#EEF1F7")
            canvas.create_text(left_margin + 2, y - 1,
                               text=self._short_money(max_value * i / 3),
                               anchor="sw", fill="#AAB4C6", font=C.font(8))

        group_w = plot_w / len(data)
        bar_w = min(16, group_w * 0.26)

        for i, item in enumerate(data):
            cx = left_margin + group_w * (i + 0.5)
            for j, key in enumerate(("income", "expense")):
                value = item[key]
                bar_h = plot_h * value / max_value
                x = cx - bar_w - 2 if j == 0 else cx + 2
                color = C.C_INCOME if j == 0 else C.C_EXPENSE
                if bar_h > 0.5:
                    # 圆角效果：用普通矩形 + 顶部小椭圆，视觉上更柔和
                    canvas.create_rectangle(x, base_y - bar_h, x + bar_w, base_y,
                                            fill=color, outline="")
                    canvas.create_oval(x, base_y - bar_h - bar_w / 2,
                                       x + bar_w, base_y - bar_h + bar_w / 2,
                                       fill=color, outline="")
            # 月份标签
            canvas.create_text(cx, base_y + 16, text=item["month"][5:] + "月",
                               fill=C.C_TEXT_MUTED, font=C.font(9))

    @staticmethod
    def _short_money(value):
        if value >= 10000:
            return "%.1f万" % (value / 10000)
        return "%d" % round(value)
