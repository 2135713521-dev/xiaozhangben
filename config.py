# -*- coding: utf-8 -*-
"""
config.py —— 全局配置

把"路径、颜色、字体、默认分类、窗口尺寸"集中放在这里。
以后想换主题色、换字体、增加默认分类，只改这个文件就行。
"""

import os

# ==================== 基本信息 ====================
APP_NAME = "小账本"
APP_VERSION = "1.0.0"
APP_SUBTITLE = "个人收支记账系统"

# ==================== 文件路径 ====================
# __file__ 是当前文件路径，os.path.abspath 转成绝对路径，dirname 取所在文件夹
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")          # 数据库存放文件夹
DB_PATH = os.path.join(DATA_DIR, "小账本.db")       # SQLite 数据库文件

# ==================== 窗口尺寸 ====================
WIN_W, WIN_H = 1100, 700             # 主窗口大小
WIN_MIN_W, WIN_MIN_H = 1000, 640     # 主窗口最小尺寸
LOGIN_W, LOGIN_H = 880, 560          # 登录窗口大小
SIDEBAR_W = 220                      # 左侧导航栏宽度

# ==================== 主题配色 ====================
# 主色（蓝色）、深色导航栏、灰色文字……统一在这里定义，界面各处引用变量
C_PRIMARY = "#2F6BFF"        # 主色：按钮、选中项
C_PRIMARY_DARK = "#1F52D6"   # 主色按下 / 悬停
C_PRIMARY_LIGHT = "#EAF0FF"  # 主色浅底：选中背景、提示底
C_BG = "#F3F5F9"             # 页面背景（浅灰）
C_CARD = "#FFFFFF"           # 卡片背景（白）
C_SIDEBAR = "#1D2942"        # 左侧导航栏背景（深蓝）
C_SIDEBAR_HOVER = "#2A3855"  # 导航项悬停
C_SIDEBAR_TEXT = "#C7D0E0"   # 导航文字
C_TEXT = "#1F2937"           # 主要文字
C_TEXT_MUTED = "#7A8598"     # 次要文字
C_BORDER = "#E4E8EF"         # 边框 / 分割线
C_INCOME = "#12A150"         # 收入：绿色
C_EXPENSE = "#E5484D"        # 支出：红色
C_WARN = "#F59E0B"           # 警告：橙色
C_DANGER = "#E5484D"         # 危险操作：红色

# 饼图配色（10 种，循环使用）
PIE_COLORS = [
    "#2F6BFF", "#FF8A3D", "#12A150", "#F2C14E", "#8B5CF6",
    "#E5484D", "#14B8A6", "#EC4899", "#64748B", "#0EA5E9",
]

# ==================== 字体 ====================
# 实际使用的字体在 ui/theme.py 里会根据系统情况校正（找不到就降级）
FONT_FAMILY = "Microsoft YaHei UI"


def font(size=11, bold=False):
    """返回 tkinter 能直接使用的字体元组，例如 ("微软雅黑", 11, "bold")。"""
    return (FONT_FAMILY, size, "bold" if bold else "normal")


# ==================== 业务常量 ====================
KIND_EXPENSE = "expense"
KIND_INCOME = "income"
KIND_TEXT = {KIND_EXPENSE: "支出", KIND_INCOME: "收入"}

# 系统默认分类（user_id 为 NULL，所有账号共享，不能删除）
# 格式：(类型, 名称)
DEFAULT_CATEGORIES = [
    (KIND_EXPENSE, "餐饮"),
    (KIND_EXPENSE, "交通"),
    (KIND_EXPENSE, "购物"),
    (KIND_EXPENSE, "学习"),
    (KIND_EXPENSE, "娱乐"),
    (KIND_EXPENSE, "居住"),
    (KIND_EXPENSE, "医疗"),
    (KIND_EXPENSE, "人情"),
    (KIND_EXPENSE, "其他"),
    (KIND_INCOME, "工资"),
    (KIND_INCOME, "兼职"),
    (KIND_INCOME, "生活费"),
    (KIND_INCOME, "奖学金"),
    (KIND_INCOME, "红包"),
    (KIND_INCOME, "其他"),
]


def money(value):
    """把数字格式化成金额字符串：1234.5 -> '¥1,234.50'"""
    return "¥{:,.2f}".format(float(value or 0))
