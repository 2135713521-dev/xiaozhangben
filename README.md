# 小账本 · 个人收支记账系统

Python 结业作业。使用 **tkinter + SQLite**，只用 Python 标准库，不依赖任何第三方包。

## 运行

需要 Python 3.8 或更高版本。在本文件夹打开命令行：

```bash
python main.py
```

首次运行会自动创建 `data/小账本.db` 并写入 15 个默认分类。

想直接看效果，先执行一次演示数据脚本，再用 `demo / 123456` 登录：

```bash
python seed_demo.py
```

清空演示数据：

```bash
python seed_demo.py --clear
```

## 功能

| 模块 | 说明 |
| --- | --- |
| 用户 | 注册、登录、多账户，不同账号数据互相隔离 |
| 记一笔 | 选支出/收入，填金额、分类、日期、备注；右侧实时显示最近 5 笔 |
| 明细 | 按日期区间、类型、分类、关键字组合查询；双击修改，删除二次确认 |
| 统计 | 按月汇总收支与结余，支出分类排行，近 6 个月趋势 |
| 图表 | Canvas 手绘圆环饼图（支出构成）与双色柱状图（近 6 个月收支） |
| 分类 | 自定义分类的新增、重命名、删除；默认分类与已被引用的分类受保护 |

## 目录结构

```
记账本/
├─ main.py            程序入口：DPI 适配、窗口与页面切换、状态栏
├─ config.py          全局配置：路径、配色、字体、窗口尺寸、默认分类
├─ database.py        数据层：建表、增删改查、统计查询
├─ auth.py            业务层：注册登录、PBKDF2 密码哈希
├─ seed_demo.py       生成演示数据
├─ data/小账本.db      SQLite 数据库（首次运行自动生成）
├─ docs/课程报告.docx  课程设计报告
└─ ui/
   ├─ theme.py        ttk 样式
   ├─ widgets.py      公共控件（卡片、按钮、日期选择器、模态对话框）
   ├─ login.py        登录 / 注册界面
   ├─ main_window.py  主窗口与左侧导航
   ├─ page_record.py  「记一笔」
   ├─ page_records.py 「明细」
   ├─ page_stats.py   「统计」
   ├─ page_chart.py   「图表」
   ├─ page_category.py「分类」
   └─ dialog_record.py 修改账单弹窗
```

## 技术要点

- **三层分离**：界面层（`ui/`）不写 SQL，数据层（`database.py`）不引用界面，业务规则集中在 `auth.py`。
- **数据库三张表**：`users`、`categories`、`records`，账单通过 `user_id`、`category_id` 两个外键关联；`records` 上建有 `(user_id, day)` 与 `(user_id, category_id)` 索引。
- **密码安全**：不存明文，PBKDF2-SHA256 加 16 字节随机盐、迭代 12 万次后存哈希。
- **防注入**：所有 SQL 使用参数化查询，条件查询用「固定片段拼接 + 参数列表」。
- **图表零依赖**：不用 matplotlib，直接用 tkinter Canvas 的 `create_arc`、`create_rectangle` 绘制，绑定 `<Configure>` 事件自适应重绘。

## 说明

- 数据全部保存在 `data/小账本.db`，删除该文件即可清空数据重新开始。
- 演示账号数据为随机生成的模拟账单，不涉及任何真实个人信息。

## 课程信息

- 课程：Python 程序设计
- 设计报告：`docs/课程报告.docx`
