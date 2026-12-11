# -*- coding: utf-8 -*-
"""
ui/dialog_record.py —— 修改账单的弹窗

在「明细」页双击一行、或点「修改选中」时弹出，复用记录页的录入逻辑。
"""

import tkinter as tk
from tkinter import ttk

import config as C
from ui import widgets


class RecordDialog(widgets.ModalDialog):
    def __init__(self, parent, app, record, on_saved=None):
        super().__init__(parent, "修改记录", width=470, height=500)
        self.app = app
        self.db = app.db
        self.user = app.user
        self.record = record
        self.on_saved = on_saved
        self.kind = record["kind"]

        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        box = tk.Frame(self, bg=C.C_CARD, padx=26, pady=20)
        box.pack(fill="both", expand=True)

        tk.Label(box, text="修改记录", bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(15, True), anchor="w").pack(anchor="w", pady=(0, 14))

        # 类型
        kind_row = tk.Frame(box, bg=C.C_CARD)
        kind_row.pack(anchor="w", pady=(0, 14))
        self.btn_expense = tk.Button(
            kind_row, text="支出", width=7, font=C.font(10, True), relief="flat",
            bd=0, cursor="hand2", pady=6,
            command=lambda: self.set_kind(C.KIND_EXPENSE))
        self.btn_expense.pack(side="left", padx=(0, 8))
        self.btn_income = tk.Button(
            kind_row, text="收入", width=7, font=C.font(10, True), relief="flat",
            bd=0, cursor="hand2", pady=6,
            command=lambda: self.set_kind(C.KIND_INCOME))
        self.btn_income.pack(side="left")

        # 金额
        tk.Label(box, text="金额", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(9), anchor="w").pack(anchor="w")
        self.var_amount = tk.StringVar(value=str(record_amount(self.record)))
        ttk.Entry(box, textvariable=self.var_amount, font=C.font(12)).pack(
            fill="x", pady=(4, 12), ipady=3)

        # 分类
        tk.Label(box, text="分类", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(9), anchor="w").pack(anchor="w")
        self.var_category = tk.StringVar()
        self.cb_category = ttk.Combobox(box, textvariable=self.var_category,
                                        state="readonly", font=C.font(10))
        self.cb_category.pack(fill="x", pady=(4, 12), ipady=2)

        # 日期
        tk.Label(box, text="日期", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(9), anchor="w").pack(anchor="w")
        self.date_picker = widgets.DatePicker(box, bg=C.C_CARD,
                                              initial=self.record["day"])
        self.date_picker.pack(anchor="w", pady=(4, 12))

        # 备注
        tk.Label(box, text="备注", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                 font=C.font(9), anchor="w").pack(anchor="w")
        self.var_note = tk.StringVar(value=self.record["note"] or "")
        ttk.Entry(box, textvariable=self.var_note, font=C.font(10)).pack(
            fill="x", pady=(4, 16), ipady=2)

        # 按钮
        btn_row = tk.Frame(box, bg=C.C_CARD)
        btn_row.pack(fill="x")
        widgets.button(btn_row, "取 消", self.destroy, kind="ghost").pack(
            side="right", padx=(8, 0))
        widgets.button(btn_row, "保 存", self.save, kind="primary").pack(side="right")

        self._paint_kind()
        self._fill_categories()

    # ------------------------------------------------------------------
    def _paint_kind(self):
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

    def set_kind(self, kind):
        self.kind = kind
        self._paint_kind()
        self._fill_categories()

    def _fill_categories(self):
        cats = self.db.list_categories(self.user["id"], kind=self.kind)
        self.categories = cats
        names = [c["name"] for c in cats]
        self.cb_category.configure(values=names)
        # 默认选中原来的分类，如果类型换了就选第一个
        current = self.record["category_name"]
        if self.kind == self.record["kind"] and current in names:
            self.var_category.set(current)
        else:
            self.var_category.set(names[0] if names else "")

    # ------------------------------------------------------------------
    def save(self):
        text = self.var_amount.get().strip()
        try:
            amount = float(text)
        except ValueError:
            return self.app.toast("金额必须是数字")
        if amount <= 0:
            return self.app.toast("金额必须大于 0")

        name = self.var_category.get()
        category = next((c for c in self.categories if c["name"] == name), None)
        if not category:
            return self.app.toast("请选择分类")

        self.db.update_record(
            self.record["id"], self.user["id"], self.kind, amount,
            category["id"], self.date_picker.get_date(), self.var_note.get(),
        )
        if self.on_saved:
            self.on_saved()
        self.app.toast("修改已保存")
        self.destroy()


def record_amount(record):
    """金额去掉多余的 .0，显示更干净：25.0 -> 25"""
    value = float(record["amount"])
    return int(value) if value == int(value) else value
