# -*- coding: utf-8 -*-
"""
ui/page_records.py —— 「明细」页面

上面是筛选栏（日期区间、类型、分类、关键字），
中间是账单表格，下面是操作按钮和合计。
双击某一行可以直接修改。
"""

import tkinter as tk
from datetime import datetime, timedelta
from tkinter import ttk

import config as C
from ui import widgets
from ui.dialog_record import RecordDialog


class RecordsPage(tk.Frame):
    COLUMNS = [
        ("day", "日期", 110, "w"),
        ("kind", "类型", 70, "center"),
        ("category", "分类", 110, "w"),
        ("amount", "金额", 120, "e"),
        ("note", "备注", 260, "w"),
    ]

    def __init__(self, master, app):
        super().__init__(master, bg=C.C_BG)
        self.app = app
        self.db = app.db
        self.user = app.user
        self.rows = []                 # 当前表格里显示的所有记录
        self._category_map = {}        # 分类名称 -> 分类 id，刷新分类下拉时更新
        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        wrap = tk.Frame(self, bg=C.C_BG, padx=28, pady=22)
        wrap.pack(fill="both", expand=True)

        widgets.page_header(
            wrap, "明细", "筛选、修改、删除你的每一笔账"
        ).pack(fill="x", pady=(0, 16))

        self._build_filter(wrap)

        # ---------- 表格 ----------
        table_card = widgets.card(wrap)
        table_card.pack(fill="both", expand=True, pady=(14, 0))
        table_inner = tk.Frame(table_card, bg=C.C_CARD)
        table_inner.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(
            table_inner, columns=[c[0] for c in self.COLUMNS],
            show="headings", selectmode="browse",
        )
        for key, title, width, anchor in self.COLUMNS:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor=anchor,
                             stretch=(key == "note"))

        scroll = ttk.Scrollbar(table_inner, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # 收入绿色、支出红色（用 tag 控制整行颜色）
        self.tree.tag_configure("income", foreground=C.C_INCOME)
        self.tree.tag_configure("expense", foreground=C.C_EXPENSE)
        self.tree.bind("<Double-1>", lambda e: self.edit_selected())

        # ---------- 底部：操作 + 合计 ----------
        footer = tk.Frame(wrap, bg=C.C_BG)
        footer.pack(fill="x", pady=(14, 0))

        widgets.button(footer, "修改选中", self.edit_selected, kind="ghost").pack(side="left")
        widgets.button(footer, "删除选中", self.delete_selected, kind="danger").pack(side="left", padx=10)

        self.summary_label = tk.Label(
            footer, text="", bg=C.C_BG, fg=C.C_TEXT_MUTED, font=C.font(10)
        )
        self.summary_label.pack(side="right")

    # ------------------------------------------------------------------
    def _build_filter(self, parent):
        box = widgets.card(parent)
        box.pack(fill="x")
        inner = tk.Frame(box, bg=C.C_CARD, padx=18, pady=14)
        inner.pack(fill="x")

        # 第一行：日期区间（右侧放快捷时间）
        row1 = tk.Frame(inner, bg=C.C_CARD)
        row1.pack(fill="x")

        tk.Label(row1, text="从", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(side="left")
        self.date_from = widgets.DatePicker(row1, bg=C.C_CARD)
        self.date_from.pack(side="left", padx=(6, 8))

        tk.Label(row1, text="到", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(side="left")
        self.date_to = widgets.DatePicker(row1, bg=C.C_CARD)
        self.date_to.pack(side="left", padx=(6, 0))

        # 右侧快捷时间（本月 / 近 30 天）
        for text, days in (("本月", None), ("近 30 天", 30)):
            link = tk.Label(row1, text=text, bg=C.C_CARD, fg=C.C_PRIMARY,
                            font=C.font(10, True), cursor="hand2")
            link.pack(side="right", padx=(10, 0))
            link.bind("<Button-1>", lambda e, d=days: self.quick_range(d))

        # 第二行：类型 + 分类 + 关键字 + 查询
        row2 = tk.Frame(inner, bg=C.C_CARD)
        row2.pack(fill="x", pady=(12, 0))

        tk.Label(row2, text="类型", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(side="left")
        self.var_kind = tk.StringVar(value="全部")
        self.cb_kind = ttk.Combobox(
            row2, textvariable=self.var_kind, state="readonly", width=6,
            values=["全部", "支出", "收入"], font=C.font(10),
        )
        self.cb_kind.pack(side="left", padx=(6, 16))
        self.cb_kind.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())

        tk.Label(row2, text="分类", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(side="left")
        self.var_category = tk.StringVar(value="全部")
        self.cb_category = ttk.Combobox(
            row2, textvariable=self.var_category, state="readonly", width=8,
            values=["全部"], font=C.font(10),
        )
        self.cb_category.pack(side="left", padx=(6, 16))
        self.cb_category.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())

        tk.Label(row2, text="关键字", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(10)).pack(side="left")
        self.var_keyword = tk.StringVar()
        entry = ttk.Entry(row2, textvariable=self.var_keyword, font=C.font(10),
                          width=16)
        entry.pack(side="left", padx=(6, 10), ipady=2)
        entry.bind("<Return>", lambda e: self.apply_filter())

        widgets.button(row2, "查询", self.apply_filter, kind="primary",
                       font_size=10, padx=16, pady=5).pack(side="left")
        widgets.button(row2, "重置", self.reset_filter, kind="ghost",
                       font_size=10, padx=14, pady=5).pack(side="left", padx=8)

        # 打开页面时默认显示「本月」，而不是全部历史数据
        today = datetime.now()
        self.date_from.set_date(today.replace(day=1).strftime("%Y-%m-%d"))
        self.date_to.set_date(today.strftime("%Y-%m-%d"))

    # ------------------------------------------------------------------
    def quick_range(self, days):
        today = datetime.now()
        if days is None:                       # 本月
            first = today.replace(day=1)
            self.date_from.set_date(first.strftime("%Y-%m-%d"))
        else:
            self.date_from.set_date((today - timedelta(days=days)).strftime("%Y-%m-%d"))
        self.date_to.set_date(today.strftime("%Y-%m-%d"))
        self.apply_filter()

    def reset_filter(self):
        self.var_kind.set("全部")
        self.var_category.set("全部")
        self.var_keyword.set("")
        today = datetime.now()
        self.date_from.set_date(today.replace(day=1).strftime("%Y-%m-%d"))
        self.date_to.set_date(today.strftime("%Y-%m-%d"))
        self.apply_filter()

    # ------------------------------------------------------------------
    def refresh(self):
        """页面显示时刷新：分类下拉 + 表格数据。"""
        cats = self.db.list_categories(self.user["id"])
        self._category_map = {c["name"]: c["id"] for c in cats}
        self.cb_category.configure(values=["全部"] + [c["name"] for c in cats])

        self.apply_filter()

    def apply_filter(self):
        kind = None
        if self.var_kind.get() == "支出":
            kind = C.KIND_EXPENSE
        elif self.var_kind.get() == "收入":
            kind = C.KIND_INCOME

        cat_name = self.var_category.get()
        category_id = self._category_map.get(cat_name) if cat_name != "全部" else None

        self.rows = self.db.list_records(
            self.user["id"],
            kind=kind,
            category_id=category_id,
            date_from=self.date_from.get_date(),
            date_to=self.date_to.get_date(),
            keyword=self.var_keyword.get().strip() or None,
        )
        self._fill_table()

    def _fill_table(self):
        self.tree.delete(*self.tree.get_children())
        income = expense = 0.0
        for r in self.rows:
            sign = "+" if r["kind"] == C.KIND_INCOME else "-"
            self.tree.insert(
                "", "end", iid=str(r["id"]),
                values=(r["day"], C.KIND_TEXT[r["kind"]],
                        r["category_name"] or "未分类",
                        sign + C.money(r["amount"]), r["note"]),
                tags=(r["kind"],),
            )
            if r["kind"] == C.KIND_INCOME:
                income += r["amount"]
            else:
                expense += r["amount"]

        self.summary_label.configure(
            text="共 %d 笔    收入 %s    支出 %s    结余 %s" % (
                len(self.rows), C.money(income), C.money(expense),
                C.money(income - expense))
        )

    # ------------------------------------------------------------------
    def _selected_row(self):
        sel = self.tree.selection()
        if not sel:
            self.app.toast("请先在表格里选中一行")
            return None
        return self.db.get_record(int(sel[0]), self.user["id"])

    def edit_selected(self):
        record = self._selected_row()
        if not record:
            return
        RecordDialog(self, self.app, record=record, on_saved=self._after_change)

    def delete_selected(self):
        record = self._selected_row()
        if not record:
            return
        from tkinter import messagebox
        ok = messagebox.askyesno(
            "确认删除",
            "确定要删除这笔记录吗？\n\n%s  %s  %s" % (
                record["day"], record["category_name"] or "",
                C.money(record["amount"])),
            parent=self.winfo_toplevel(),
        )
        if not ok:
            return
        self.db.delete_record(record["id"], self.user["id"])
        self._after_change()
        self.app.toast("已删除")

    def _after_change(self):
        self.app.main_window.refresh_all()
