# -*- coding: utf-8 -*-
"""
ui/page_category.py —— 「分类管理」页面

支出、收入两列分类，可以新增、重命名、删除自定义分类。
系统默认分类受保护：不能改名、不能删除。
"""

import tkinter as tk
from tkinter import messagebox, ttk

import config as C
from ui import widgets


class CategoryPage(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=C.C_BG)
        self.app = app
        self.db = app.db
        self.user = app.user
        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        wrap = tk.Frame(self, bg=C.C_BG, padx=28, pady=22)
        wrap.pack(fill="both", expand=True)

        widgets.page_header(
            wrap, "分类管理", "默认分类不能删除，你可以添加自己的分类"
        ).pack(fill="x", pady=(0, 18))

        body = tk.Frame(wrap, bg=C.C_BG)
        body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=1, uniform="cat")
        body.grid_columnconfigure(1, weight=1, uniform="cat")
        body.grid_rowconfigure(0, weight=1)

        self.trees = {}
        self._build_column(body, C.KIND_EXPENSE, "支出分类", 0, C.C_EXPENSE)
        self._build_column(body, C.KIND_INCOME, "收入分类", 1, C.C_INCOME)

    # ------------------------------------------------------------------
    def _build_column(self, parent, kind, title, col, color):
        box = widgets.card(parent)
        box.grid(row=0, column=col, sticky="nsew",
                 padx=(0, 14) if col == 0 else 0)
        inner = tk.Frame(box, bg=C.C_CARD, padx=18, pady=16)
        inner.pack(fill="both", expand=True)

        head = tk.Frame(inner, bg=C.C_CARD)
        head.pack(fill="x", pady=(0, 10))
        dot = tk.Canvas(head, width=10, height=10, bg=C.C_CARD, highlightthickness=0)
        dot.create_oval(0, 0, 10, 10, fill=color, outline="")
        dot.pack(side="left")
        tk.Label(head, text=title, bg=C.C_CARD, fg=C.C_TEXT,
                 font=C.font(12, True)).pack(side="left", padx=(8, 0))
        count_label = tk.Label(head, text="", bg=C.C_CARD, fg=C.C_TEXT_MUTED,
                               font=C.font(9))
        count_label.pack(side="right")

        tree = ttk.Treeview(inner, columns=("name", "src"), show="headings",
                            selectmode="browse", height=12)
        tree.heading("name", text="分类名称")
        tree.heading("src", text="来源")
        tree.column("name", width=150, anchor="w")
        tree.column("src", width=70, anchor="center")
        tree.pack(fill="both", expand=True)
        tree.tag_configure("custom", foreground=C.C_PRIMARY)
        self.trees[kind] = tree

        btn_row = tk.Frame(inner, bg=C.C_CARD)
        btn_row.pack(fill="x", pady=(12, 0))
        widgets.button(btn_row, "添加", lambda: self.add_category(kind),
                       kind="primary", font_size=10, padx=16, pady=6).pack(side="left")
        widgets.button(btn_row, "重命名", lambda: self.rename_category(kind),
                       kind="ghost", font_size=10, padx=14, pady=6).pack(side="left", padx=8)
        widgets.button(btn_row, "删除", lambda: self.delete_category(kind),
                       kind="danger", font_size=10, padx=14, pady=6).pack(side="left")

        tree._count_label = count_label

    # ------------------------------------------------------------------
    def refresh(self):
        for kind, tree in self.trees.items():
            cats = self.db.list_categories(self.user["id"], kind=kind)
            tree.delete(*tree.get_children())
            custom = 0
            for c in cats:
                is_default = c["user_id"] is None
                if not is_default:
                    custom += 1
                tree.insert("", "end", iid=str(c["id"]),
                            values=(c["name"], "默认" if is_default else "自定义"),
                            tags=() if is_default else ("custom",))
            tree._count_label.configure(
                text="共 %d 个（自定义 %d）" % (len(cats), custom))

    # ------------------------------------------------------------------
    def _selected(self, kind):
        tree = self.trees[kind]
        sel = tree.selection()
        if not sel:
            self.app.toast("请先选中一个分类")
            return None
        return self.db.get_category(int(sel[0]))

    def add_category(self, kind):
        NameDialog(self, self.app, kind, self._after_change)

    def rename_category(self, kind):
        cat = self._selected(kind)
        if not cat:
            return
        if cat["user_id"] is None:
            return self.app.toast("系统默认分类不能改名")
        NameDialog(self, self.app, kind, self._after_change,
                   title="重命名分类", category=cat)

    def delete_category(self, kind):
        cat = self._selected(kind)
        if not cat:
            return
        if cat["user_id"] is None:
            return self.app.toast("系统默认分类不能删除")
        ok = messagebox.askyesno(
            "确认删除",
            "确定删除分类「%s」吗？" % cat["name"],
            parent=self.winfo_toplevel(),
        )
        if not ok:
            return
        try:
            self.db.delete_category(cat["id"])
        except ValueError as exc:
            messagebox.showwarning("无法删除", str(exc), parent=self.winfo_toplevel())
            return
        self._after_change()
        self.app.toast("已删除分类")

    def _after_change(self):
        self.app.main_window.refresh_all()


class NameDialog(widgets.ModalDialog):
    """输入 / 修改分类名称的小弹窗"""

    def __init__(self, parent, app, kind, on_saved,
                 title="添加分类", category=None):
        super().__init__(parent, title, width=380, height=210)
        self.app = app
        self.db = app.db
        self.user = app.user
        self.kind = kind
        self.on_saved = on_saved
        self.category = category

        box = tk.Frame(self, bg=C.C_CARD, padx=24, pady=20)
        box.pack(fill="both", expand=True)

        tk.Label(box, text="%s名称" % C.KIND_TEXT[kind], bg=C.C_CARD,
                 fg=C.C_TEXT, font=C.font(11, True), anchor="w").pack(anchor="w")

        self.var_name = tk.StringVar(
            value=category["name"] if category else "")
        entry = ttk.Entry(box, textvariable=self.var_name, font=C.font(11))
        entry.pack(fill="x", pady=(10, 16), ipady=3)
        entry.focus_set()
        entry.bind("<Return>", lambda e: self.save())

        btn_row = tk.Frame(box, bg=C.C_CARD)
        btn_row.pack(fill="x")
        widgets.button(btn_row, "取 消", self.destroy, kind="ghost").pack(
            side="right", padx=(8, 0))
        widgets.button(btn_row, "保 存", self.save, kind="primary").pack(side="right")

    def save(self):
        name = self.var_name.get().strip()
        if not name:
            return self.app.toast("分类名称不能为空")
        if len(name) > 8:
            return self.app.toast("分类名称最多 8 个字")
        try:
            if self.category:
                self.db.rename_category(self.category["id"], name)
            else:
                self.db.add_category(self.user["id"], name, self.kind)
        except ValueError as exc:
            return self.app.toast(str(exc))
        self.on_saved()
        self.app.toast("已保存")
        self.destroy()
