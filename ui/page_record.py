# -*- coding: utf-8 -*-
"""
ui/page_record.py —— 「记一笔」页面

左边是录入表单：类型（支出/收入）、金额、分类、日期、备注。
右边显示最近 5 笔，方便记完马上确认有没有记对。
"""

import tkinter as tk
from datetime import datetime
from tkinter import ttk

import config as C
from ui import widgets


class RecordPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=C.C_BG)
        self.app = app
        self.db = app.db
        self.user = app.user
        self.kind = C.KIND_EXPENSE       # 当前选中的类型

        self._build()
        self._paint_kind_buttons()       # 让"支出"按钮一开始就是选中状态

    # ------------------------------------------------------------------
    def _build(self):
        wrap = tk.Frame(self, bg=C.C_BG, padx=28, pady=22)
        wrap.pack(fill="both", expand=True)

        widgets.page_header(
            wrap, "记一笔", "选择类型、填好金额，点保存即可"
        ).pack(fill="x", pady=(0, 18))

        body = tk.Frame(wrap, bg=C.C_BG)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=3, uniform="col")
        body.grid_columnconfigure(1, weight=2, uniform="col")
        body.grid_rowconfigure(0, weight=1)

        self._build_form(body)
        self._build_recent(body)

    # ------------------------------------------------------------------
    # 左：录入表单
    # ------------------------------------------------------------------
    def _build_form(self, parent):
        box = widgets.card(parent)
        box.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        inner = tk.Frame(box, bg=C.C_CARD, padx=26, pady=24)
        inner.pack(fill="both", expand=True)

        # ---------- 类型切换 ----------
        tk.Label(inner, text="类型", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10), anchor="w").pack(anchor="w")
        kind_row = tk.Frame(inner, bg=C.C_CARD)
        kind_row.pack(anchor="w", pady=(8, 20))

        self.btn_expense = tk.Button(
            kind_row, text="支出", width=8, font=C.font(11, True), relief="flat",
            bd=0, cursor="hand2", pady=7,
            command=lambda: self.set_kind(C.KIND_EXPENSE),
        )
        self.btn_expense.pack(side="left", padx=(0, 10))
        self.btn_income = tk.Button(
            kind_row, text="收入", width=8, font=C.font(11, True), relief="flat",
            bd=0, cursor="hand2", pady=7,
            command=lambda: self.set_kind(C.KIND_INCOME),
        )
        self.btn_income.pack(side="left")

        # ---------- 金额 ----------
        tk.Label(inner, text="金额", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10), anchor="w").pack(anchor="w")
        amount_box = tk.Frame(inner, bg=C.C_CARD)
        amount_box.pack(fill="x", pady=(6, 20))
        tk.Label(amount_box, text="¥", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(20)).pack(side="left", padx=(0, 6))
        self.var_amount = tk.StringVar()
        self.entry_amount = tk.Entry(
            amount_box, textvariable=self.var_amount, font=C.font(22, True),
            bg="#F8FAFD", fg=C.C_TEXT, relief="flat", bd=0,
            insertbackground=C.C_TEXT, highlightthickness=1,
            highlightbackground=C.C_BORDER, highlightcolor=C.C_PRIMARY,
        )
        self.entry_amount.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry_amount.bind("<Return>", lambda e: self.save())

        # ---------- 分类 ----------
        tk.Label(inner, text="分类", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10), anchor="w").pack(anchor="w")
        self.var_category = tk.StringVar()
        self.cb_category = ttk.Combobox(
            inner, textvariable=self.var_category, state="readonly",
            font=C.font(11), height=10,
        )
        self.cb_category.pack(fill="x", pady=(6, 20), ipady=3)
        self.cb_category.bind("<<ComboboxSelected>>", self._on_category_change)

        # ---------- 日期 ----------
        tk.Label(inner, text="日期", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10), anchor="w").pack(anchor="w")
        date_row = tk.Frame(inner, bg=C.C_CARD)
        date_row.pack(fill="x", pady=(6, 20))
        self.date_picker = widgets.DatePicker(date_row, bg=C.C_CARD)
        self.date_picker.pack(side="left")
        quick = tk.Label(date_row, text="今天", bg=C.C_CARD, fg=C.C_PRIMARY,
                         font=C.font(10, True), cursor="hand2")
        quick.pack(side="left", padx=(12, 0))
        quick.bind("<Button-1>", lambda e: self.date_picker.set_date(
            datetime.now().strftime("%Y-%m-%d")))

        # ---------- 备注 ----------
        tk.Label(inner, text="备注（选填）", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10), anchor="w").pack(anchor="w")
        self.var_note = tk.StringVar()
        entry_note = ttk.Entry(inner, textvariable=self.var_note, font=C.font(11))
        entry_note.pack(fill="x", pady=(6, 24), ipady=3)

        # ---------- 保存按钮 ----------
        save_btn = tk.Button(
            inner, text="保 存", command=self.save,
            bg=C.C_PRIMARY, fg="#FFFFFF", activebackground=C.C_PRIMARY_DARK,
            activeforeground="#FFFFFF", font=C.font(12, True),
            relief="flat", bd=0, cursor="hand2", pady=11,
        )
        save_btn.pack(fill="x")
        save_btn.bind("<Enter>", lambda e: save_btn.configure(bg=C.C_PRIMARY_DARK))
        save_btn.bind("<Leave>", lambda e: save_btn.configure(bg=C.C_PRIMARY))

        self.hint = tk.Label(inner, text="", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                             font=C.font(9))
        self.hint.pack(pady=(10, 0))

    # ------------------------------------------------------------------
    # 右：最近 5 笔
    # ------------------------------------------------------------------
    def _build_recent(self, parent):
        box = widgets.card(parent)
        box.grid(row=0, column=1, sticky="nsew")
        inner = tk.Frame(box, bg=C.C_CARD, padx=20, pady=20)
        inner.pack(fill="both", expand=True)

        head = tk.Frame(inner, bg=C.C_CARD)
        head.pack(fill="x", pady=(0, 12))
        tk.Label(head, text="最近记录", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(12, True)).pack(side="left")
        more = tk.Label(head, text="查看全部", bg=C.C_CARD, fg=C.C_PRIMARY,
                        font=C.font(9, True), cursor="hand2")
        more.pack(side="right")
        more.bind("<Button-1>", lambda e: self.app.main_window.show_page("records"))

        self.recent_box = tk.Frame(inner, bg=C.C_CARD)
        self.recent_box.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    def refresh(self):
        self._fill_categories(reset=False)
        self._fill_recent()

    def set_kind(self, kind):
        self.kind = kind
        self._paint_kind_buttons()
        self._fill_categories(reset=True)

    def _paint_kind_buttons(self):
        for btn, k in ((self.btn_expense, C.KIND_EXPENSE),
                       (self.btn_income, C.KIND_INCOME)):
            if k == self.kind:
                btn.configure(bg=C.C_PRIMARY, fg="#FFFFFF",
                              activebackground=C.C_PRIMARY_DARK,
                              activeforeground="#FFFFFF")
            else:
                btn.configure(bg="#F1F4FA", fg=C.C_TEXT_MUTED,
                              activebackground="#E7ECF5",
                              activeforeground=C.C_TEXT_MUTED)

    def _fill_categories(self, reset=False):
        cats = self.db.list_categories(self.user["id"], kind=self.kind)
        self.categories = cats
        names = [c["name"] for c in cats]
        self.cb_category.configure(values=names)
        if reset or self.var_category.get() not in names:
            self.var_category.set(names[0] if names else "")

    def _on_category_change(self, _event=None):
        pass

    def _fill_recent(self):
        for child in self.recent_box.winfo_children():
            child.destroy()

        rows = self.db.list_records(self.user["id"], limit=5)
        if not rows:
            tk.Label(self.recent_box, text="还没有记录\n\n在左边记下第一笔吧",
                     bg=C.C_CARD, fg=C.C_TEXT_MUTED, font=C.font(10),
                     justify="center").pack(pady=40)
            return

        for r in rows:
            row = tk.Frame(self.recent_box, bg=C.C_CARD)
            row.pack(fill="x", pady=6)

            color = C.C_INCOME if r["kind"] == C.KIND_INCOME else C.C_EXPENSE
            sign = "+" if r["kind"] == C.KIND_INCOME else "-"
            left = tk.Frame(row, bg=C.C_CARD)
            left.pack(side="left", fill="x", expand=True)
            tk.Label(left, text=r["category_name"] or "未分类", bg=C.C_CARD,
                     fg=C.C_TEXT, font=C.font(10, True), anchor="w").pack(anchor="w")
            tk.Label(left, text=r["day"] + ("  " + r["note"] if r["note"] else ""),
                     bg=C.C_CARD, fg=C.C_TEXT_MUTED, font=C.font(9),
                     anchor="w").pack(anchor="w")

            tk.Label(row, text="%s%s" % (sign, C.money(r["amount"])[1:]),
                     bg=C.C_CARD, fg=color, font=C.font(11, True)).pack(side="right")

    # ------------------------------------------------------------------
    def save(self):
        """校验输入 → 写入数据库 → 清空表单 → 刷新其他页面。"""
        text = self.var_amount.get().strip()
        if not text:
            return self.app.toast("请输入金额")
        try:
            amount = float(text)
        except ValueError:
            return self.app.toast("金额必须是数字，例如 25.5")
        if amount <= 0:
            return self.app.toast("金额必须大于 0")
        if amount > 10_000_000:
            return self.app.toast("金额太大了，检查一下是否输错")

        name = self.var_category.get()
        category = next((c for c in self.categories if c["name"] == name), None)
        if not category:
            return self.app.toast("请先选择分类")

        day = self.date_picker.get_date()
        self.db.add_record(self.user["id"], self.kind, amount,
                           category["id"], day, self.var_note.get())

        self.var_amount.set("")
        self.var_note.set("")
        self.entry_amount.focus_set()

        self._fill_recent()
        self.app.main_window.refresh_all()
        self.hint.configure(text="已保存：%s  %s %s" % (
            C.KIND_TEXT[self.kind], name, C.money(amount)))
        self.app.toast("记录成功")
