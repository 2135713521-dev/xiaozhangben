
import sys
import tkinter as tk
from tkinter import messagebox

import config as C
from auth import AuthService
from database import Database
from ui import theme
from ui.login import LoginView
from ui.main_window import MainWindow

# 状态栏默认显示的文字（没有操作提示时显示它）
STATUS_HOME = "小账本 · 个人收支记账系统 · Python + tkinter + SQLite"
STATUS_H = 26                      # 状态栏高度，登录窗口要相应加高


def enable_hidpi():
   
    if sys.platform != "win32":
        return
    try:
        import ctypes
        # 1 = 系统 DPI 感知，2 = 每显示器 DPI 感知（更清楚，但要求更高）
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


class App(tk.Tk):
    """整个程序的主窗口。它既是窗口，也是各页面共享的"总管家"。"""

    def __init__(self):
        # 注意：DPI 设置必须在创建 Tk() 之前执行
        super().__init__()

        self.title(C.APP_NAME)
        self.configure(bg=C.C_BG)
        self.resizable(True, True)

        # ---------- 数据层 / 业务层 ----------
        self.db = Database()
        self.auth = AuthService(self.db)

        # ---------- 当前登录的用户，未登录时是 None ----------
        self.user = None
        self.main_window = None
        self.login_view = None
        self.current_page = None

        # ---------- 主题样式 ----------
        theme.init_style(self)
        theme.resolve_font(self)

        # ---------- 底部状态栏：显示「记录成功」这类提示 ----------
        self._status_after = None
        self._build_statusbar()

        # 所有页面都装在 container 里，切换时清空重建
        self.container = tk.Frame(self, bg=C.C_BG)
        self.container.pack(fill="both", expand=True)

        # 关闭窗口时先关数据库
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # 先显示登录界面
        self.show_login()

    # ------------------------------------------------------------------
    # 页面切换
    # ------------------------------------------------------------------
    def show_login(self):
        """显示登录界面（登录成功前、以及退出登录后都回到这里）。"""
        self.user = None
        self.main_window = None
        self.title(C.APP_NAME + " - 登录")
        self.resizable(False, False)          # 登录窗不允许拉大
        self._set_window_size(C.LOGIN_W, C.LOGIN_H + STATUS_H)
        self._clear_container()

        self.login_view = LoginView(self.container, self.auth, self.on_login_success)
        self.login_view.pack(fill="both", expand=True)

    def on_login_success(self, user):
        """登录 / 注册成功后的回调，参数 user 是数据库里查出来的用户信息。"""
        self.user = user
        self.title("%s - %s 的账本" % (C.APP_NAME, user["username"]))
        self.resizable(True, True)
        self._set_window_size(C.WIN_W, C.WIN_H + STATUS_H,
                              min_w=C.WIN_MIN_W, min_h=C.WIN_MIN_H + STATUS_H)
        self._clear_container()

        self.main_window = MainWindow(self.container, self)
        self.main_window.pack(fill="both", expand=True)
        self.toast("欢迎回来，%s" % user["username"])

    def logout(self):
        """退出登录：清空当前用户，回到登录界面。"""
        if not messagebox.askyesno("退出登录", "确定要退出当前账号吗？",
                                   parent=self):
            return
        self.toast("已退出登录")
        self.show_login()

    # ------------------------------------------------------------------
    # 工具方法
    # ------------------------------------------------------------------
    def _build_statusbar(self):
        """窗口最底下的一条状态栏，用来显示临时提示。"""
        bar = tk.Frame(self, bg=C.C_CARD, height=STATUS_H)
        bar.pack(side="bottom", fill="x")
        bar.pack_propagate(False)
        tk.Frame(bar, bg=C.C_BORDER, height=1).pack(fill="x")
        self.status_label = tk.Label(
            bar, text=STATUS_HOME, bg=C.C_CARD, fg=C.C_TEXT_MUTED,
            font=C.font(9), anchor="w", padx=18,
        )
        self.status_label.pack(fill="both", expand=True)

    def toast(self, text):
        """在底部状态栏显示一条提示，2.6 秒后自动恢复默认文字。"""
        self.status_label.configure(text=text, fg=C.C_PRIMARY)
        if self._status_after:
            self.after_cancel(self._status_after)
        self._status_after = self.after(2600, self._reset_status)

    def _reset_status(self):
        self.status_label.configure(text=STATUS_HOME, fg=C.C_TEXT_MUTED)
        self._status_after = None

    def _clear_container(self):
        """把 container 里原来的界面全部销毁，准备画新界面。"""
        for child in self.container.winfo_children():
            child.destroy()

    def _set_window_size(self, width, height, min_w=None, min_h=None):
        """设置窗口大小并居中显示。"""
        if min_w and min_h:
            self.minsize(min_w, min_h)
        else:
            self.minsize(1, 1)
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2 - 30)   # 稍微往上一点，视觉更居中
        self.geometry("%dx%d+%d+%d" % (width, height, x, y))

    # ------------------------------------------------------------------
    def on_close(self):
        """点右上角 × 时：关闭数据库连接，然后退出。"""
        try:
            self.db.close()
        except Exception:
            pass
        self.destroy()


def main():
    enable_hidpi()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
