# -*- coding: utf-8 -*-
"""
seed_demo.py —— 生成演示数据

为什么需要它：
    刚装好的程序是空的，演示时图表、统计页都是空白，看不出效果。
    运行这个脚本会创建一个演示账号，并灌入今年 1 月到今天的模拟账单。

用法（在「记账本」文件夹里）：
    python seed_demo.py            # 生成演示数据（已有旧数据会先清空）
    python seed_demo.py --clear    # 只清空演示账号的数据

演示账号：
    用户名 demo    密码 123456
"""

import random
import sys
from datetime import datetime, timedelta

import config as C
from auth import AuthService
from database import Database

DEMO_USER = "demo"
DEMO_PWD = "123456"

# 常见的备注，让数据看起来像真的
FOOD_NOTES = ["午饭", "晚饭", "早餐", "奶茶", "外卖", "食堂", "和朋友吃饭", "水果"]
TRAFFIC_NOTES = ["地铁", "公交", "打车", "共享单车", "回家高铁"]
SHOP_NOTES = ["日用品", "衣服", "超市采购", "纸巾洗衣液", "护肤品"]
FUN_NOTES = ["电影", "游戏充值", "KTV", "演唱会", "周末出游"]
STUDY_NOTES = ["买书", "网课", "文具", "打印资料"]
MED_NOTES = ["感冒药", "体检", "看牙"]
PART_NOTES = ["家教", "发传单", "帮同学做设计", "周末兼职"]


def random_day(rng, year, month, max_day):
    """在指定月份里随机取一天，且不超过 max_day。"""
    last = min(max_day, 28 if month == 2 else 30)
    return "%04d-%02d-%02d" % (year, month, rng.randint(1, max(1, last)))


def month_records(rng, year, month, last_day):
    """生成某个月的账单列表：[(日期, 类型, 分类名, 金额, 备注), ...]"""
    out = []

    def add(day, kind, cat, amount, note):
        if day <= last_day:
            out.append(("%04d-%02d-%02d" % (year, month, day),
                        kind, cat, round(amount, 2), note))

    # ---- 固定收入 / 固定支出 ----
    add(1, C.KIND_INCOME, "生活费", 1500, "家里打的生活费")
    add(10, C.KIND_INCOME, "工资", rng.uniform(5600, 6400), "本月工资")
    add(5, C.KIND_EXPENSE, "居住", 800, "房租")
    add(6, C.KIND_EXPENSE, "居住", rng.uniform(60, 160), "水电费")

    # ---- 餐饮：一个月十几次，金额都不大 ----
    for _ in range(rng.randint(10, 16)):
        add(rng.randint(1, 28), C.KIND_EXPENSE, "餐饮",
            rng.choice([12, 15, 18, 20, 22, 25, 28, 32, 38, 45]),
            rng.choice(FOOD_NOTES))

    # ---- 交通 ----
    for _ in range(rng.randint(4, 7)):
        add(rng.randint(1, 28), C.KIND_EXPENSE, "交通",
            rng.choice([3, 4, 5, 8, 12, 15, 18, 25]),
            rng.choice(TRAFFIC_NOTES))

    # ---- 购物 ----
    for _ in range(rng.randint(1, 3)):
        add(rng.randint(1, 28), C.KIND_EXPENSE, "购物",
            rng.choice([39, 59, 88, 129, 168, 259, 399]),
            rng.choice(SHOP_NOTES))

    # ---- 娱乐 ----
    for _ in range(rng.randint(0, 2)):
        add(rng.randint(1, 28), C.KIND_EXPENSE, "娱乐",
            rng.choice([30, 45, 60, 88, 120]),
            rng.choice(FUN_NOTES))

    # ---- 学习（概率出现） ----
    if rng.random() < 0.7:
        add(rng.randint(1, 28), C.KIND_EXPENSE, "学习",
            rng.choice([25, 39, 59, 99, 128]),
            rng.choice(STUDY_NOTES))

    # ---- 医疗（小概率） ----
    if rng.random() < 0.25:
        add(rng.randint(1, 28), C.KIND_EXPENSE, "医疗",
            rng.choice([20, 45, 86, 160]),
            rng.choice(MED_NOTES))

    # ---- 兼职收入（小概率） ----
    if rng.random() < 0.5:
        add(rng.randint(1, 28), C.KIND_INCOME, "兼职",
            rng.choice([200, 300, 450, 600]),
            rng.choice(PART_NOTES))

    # ---- 红包（小概率） ----
    if rng.random() < 0.4:
        add(rng.randint(1, 28), C.KIND_INCOME, "红包",
            rng.choice([50, 100, 200]),
            "收到红包")

    return out


def build_all_records(rng):
    """从今年 1 月一直生成到当前月份。"""
    today = datetime.now()
    all_records = []
    for month in range(1, today.month + 1):
        last_day = today.day if month == today.month else 31
        all_records.extend(month_records(rng, today.year, month, last_day))

    # 本月至少保证有 6 笔支出，否则饼图太空
    this_month = [r for r in all_records
                  if r[0].startswith(today.strftime("%Y-%m"))]
    if len(this_month) < 6:
        for i in range(6 - len(this_month)):
            day = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            all_records.append((day, C.KIND_EXPENSE, "餐饮",
                                rng.choice([15, 20, 25, 32]),
                                rng.choice(FOOD_NOTES)))
    return all_records


def clear_demo(db):
    """删掉演示账号以及它的所有数据（外键 ON DELETE CASCADE 会自动清理）。"""
    user = db.get_user(DEMO_USER)
    if not user:
        return 0
    with db.conn:
        cur = db.conn.execute("DELETE FROM users WHERE id = ?", (user["id"],))
    return cur.rowcount


def main():
    only_clear = "--clear" in sys.argv

    db = Database()
    auth = AuthService(db)

    old = clear_demo(db)
    if old:
        print("已清空旧的演示账号数据。")

    if only_clear:
        db.close()
        print("完成：演示数据已清空。")
        return

    user = auth.register(DEMO_USER, DEMO_PWD, DEMO_PWD)
    print("已创建演示账号：%s / %s" % (DEMO_USER, DEMO_PWD))

    # 查出分类名称对应的 id
    cat_ids = {(c["kind"], c["name"]): c["id"]
               for c in db.list_categories(user["id"])}

    rng = random.Random(2026)          # 固定随机种子，每次生成的数据一样
    rows = build_all_records(rng)
    rows.sort(key=lambda r: r[0])      # 按日期排序，插入更整齐

    count = 0
    for day, kind, cat_name, amount, note in rows:
        cat_id = cat_ids.get((kind, cat_name))
        if not cat_id:
            continue
        db.add_record(user["id"], kind, amount, cat_id, day, note)
        count += 1

    # 顺便给演示账号加两个自定义分类，展示分类管理功能
    for name in ("宠物", "健身"):
        try:
            db.add_category(user["id"], name, C.KIND_EXPENSE)
        except ValueError:
            pass

    db.close()
    print("完成：共写入 %d 条账单记录，时间范围 %s ~ %s。" % (
        count, rows[0][0] if rows else "-", rows[-1][0] if rows else "-"))
    print("现在运行 python main.py，用 demo / 123456 登录即可看到效果。")


if __name__ == "__main__":
    main()
