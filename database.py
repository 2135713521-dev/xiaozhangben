
import os
import sqlite3
from datetime import datetime

import config


def now_str():
    """当前时间字符串，例如 2026-12-09 21:30:00"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Database:
    """数据库操作类：创建时就连接数据库并建好表。"""

    def __init__(self, db_path=None):
        self.db_path = db_path or config.DB_PATH
        # 确保 data 文件夹存在，否则 SQLite 打不开文件
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        self.conn = sqlite3.connect(self.db_path)
        # row_factory 让查询结果可以用 row["字段名"] 取值，比下标好读
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

        self._create_tables()
        self._seed_default_categories()

    # ------------------------------------------------------------------
    # 建表
    # ------------------------------------------------------------------
    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                username    TEXT    NOT NULL UNIQUE,
                pwd_hash    TEXT    NOT NULL,
                salt        TEXT    NOT NULL,
                created_at  TEXT    NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT    NOT NULL,
                kind     TEXT    NOT NULL CHECK (kind IN ('income', 'expense')),
                user_id  INTEGER,                       -- NULL 表示系统默认分类
                sort_no  INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS records (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id     INTEGER NOT NULL,
                kind        TEXT    NOT NULL CHECK (kind IN ('income', 'expense')),
                amount      REAL    NOT NULL CHECK (amount > 0),
                category_id INTEGER NOT NULL,
                day         TEXT    NOT NULL,           -- 日期 YYYY-MM-DD
                note        TEXT    NOT NULL DEFAULT '',
                created_at  TEXT    NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)
        # 索引：按用户 + 日期查询是最高频的操作
        cur.execute("CREATE INDEX IF NOT EXISTS idx_records_user_day ON records(user_id, day)")
        cur.execute("CREATE INDEX IF NOT EXISTS idx_records_user_cat ON records(user_id, category_id)")
        self.conn.commit()

    def _seed_default_categories(self):
        """第一次运行时，把默认分类写进数据库。"""
        count = self.conn.execute(
            "SELECT COUNT(*) FROM categories WHERE user_id IS NULL"
        ).fetchone()[0]
        if count > 0:
            return
        for sort_no, (kind, name) in enumerate(config.DEFAULT_CATEGORIES):
            self.conn.execute(
                "INSERT INTO categories (name, kind, user_id, sort_no) VALUES (?, ?, NULL, ?)",
                (name, kind, sort_no),
            )
        self.conn.commit()

    # ------------------------------------------------------------------
    # 用户相关
    # ------------------------------------------------------------------
    def create_user(self, username, pwd_hash, salt):
        """新建用户，返回新用户的 id。用户名重复时抛 sqlite3.IntegrityError。"""
        cur = self.conn.execute(
            "INSERT INTO users (username, pwd_hash, salt, created_at) VALUES (?, ?, ?, ?)",
            (username, pwd_hash, salt, now_str()),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_user(self, username):
        row = self.conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        return dict(row) if row else None

    def get_user_by_id(self, user_id):
        row = self.conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        return dict(row) if row else None

    # ------------------------------------------------------------------
    # 分类相关
    # ------------------------------------------------------------------
    def list_categories(self, user_id, kind=None):
        """列出某用户能用的分类：系统默认分类 + 他自己的自定义分类。"""
        sql = ("SELECT * FROM categories "
               "WHERE (user_id IS NULL OR user_id = ?)")
        params = [user_id]
        if kind:
            sql += " AND kind = ?"
            params.append(kind)
        sql += " ORDER BY sort_no, id"
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def get_category(self, category_id):
        row = self.conn.execute(
            "SELECT * FROM categories WHERE id = ?", (category_id,)
        ).fetchone()
        return dict(row) if row else None

    def add_category(self, user_id, name, kind):
        """新增自定义分类，返回新分类 id。同名分类已存在时抛 ValueError。"""
        name = name.strip()
        exists = self.conn.execute(
            "SELECT id FROM categories WHERE name = ? AND kind = ? "
            "AND (user_id IS NULL OR user_id = ?)",
            (name, kind, user_id),
        ).fetchone()
        if exists:
            raise ValueError("已经有叫「%s」的%s分类了" % (name, config.KIND_TEXT[kind]))
        cur = self.conn.execute(
            "INSERT INTO categories (name, kind, user_id, sort_no) VALUES (?, ?, ?, 999)",
            (name, kind, user_id),
        )
        self.conn.commit()
        return cur.lastrowid

    def rename_category(self, category_id, new_name):
        new_name = new_name.strip()
        cat = self.get_category(category_id)
        if not cat:
            raise ValueError("分类不存在")
        if cat["user_id"] is None:
            raise ValueError("系统默认分类不能改名")
        if not new_name:
            raise ValueError("分类名称不能为空")
        exists = self.conn.execute(
            "SELECT id FROM categories WHERE name = ? AND kind = ? "
            "AND user_id = ? AND id != ?",
            (new_name, cat["kind"], cat["user_id"], category_id),
        ).fetchone()
        if exists:
            raise ValueError("已经有叫「%s」的分类了" % new_name)
        self.conn.execute(
            "UPDATE categories SET name = ? WHERE id = ?", (new_name, category_id)
        )
        self.conn.commit()

    def delete_category(self, category_id):
        """删除自定义分类。默认分类、或分类下还有账单时不允许删除。"""
        cat = self.get_category(category_id)
        if not cat:
            raise ValueError("分类不存在")
        if cat["user_id"] is None:
            raise ValueError("系统默认分类不能删除")
        used = self.conn.execute(
            "SELECT COUNT(*) FROM records WHERE category_id = ?", (category_id,)
        ).fetchone()[0]
        if used > 0:
            raise ValueError("该分类下还有 %d 笔账单，不能删除" % used)
        self.conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.conn.commit()

    # ------------------------------------------------------------------
    # 账单相关（增删改查）
    # ------------------------------------------------------------------
    def add_record(self, user_id, kind, amount, category_id, day, note=""):
        cur = self.conn.execute(
            "INSERT INTO records (user_id, kind, amount, category_id, day, note, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, kind, round(float(amount), 2), category_id, day, note.strip(), now_str()),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_record(self, record_id, user_id, kind, amount, category_id, day, note=""):
        self.conn.execute(
            "UPDATE records SET kind = ?, amount = ?, category_id = ?, day = ?, note = ? "
            "WHERE id = ? AND user_id = ?",
            (kind, round(float(amount), 2), category_id, day, note.strip(), record_id, user_id),
        )
        self.conn.commit()

    def delete_record(self, record_id, user_id):
        self.conn.execute(
            "DELETE FROM records WHERE id = ? AND user_id = ?", (record_id, user_id)
        )
        self.conn.commit()

    def get_record(self, record_id, user_id):
        row = self.conn.execute(
            "SELECT r.*, c.name AS category_name FROM records r "
            "LEFT JOIN categories c ON c.id = r.category_id "
            "WHERE r.id = ? AND r.user_id = ?",
            (record_id, user_id),
        ).fetchone()
        return dict(row) if row else None

    def list_records(self, user_id, kind=None, category_id=None,
                     date_from=None, date_to=None, keyword=None, limit=None):
        """按条件查询账单（新的在前）。所有参数都是可选的筛选条件。"""
        sql = ("SELECT r.*, c.name AS category_name FROM records r "
               "LEFT JOIN categories c ON c.id = r.category_id "
               "WHERE r.user_id = ?")
        params = [user_id]

        if kind:
            sql += " AND r.kind = ?"
            params.append(kind)
        if category_id:
            sql += " AND r.category_id = ?"
            params.append(category_id)
        if date_from:
            sql += " AND r.day >= ?"
            params.append(date_from)
        if date_to:
            sql += " AND r.day <= ?"
            params.append(date_to)
        if keyword:
            sql += " AND (r.note LIKE ? OR c.name LIKE ?)"
            like = "%" + keyword.strip() + "%"
            params.extend([like, like])

        sql += " ORDER BY r.day DESC, r.id DESC"
        if limit:
            sql += " LIMIT ?"
            params.append(limit)
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    # ------------------------------------------------------------------
    # 统计查询
    # ------------------------------------------------------------------
    def summary(self, user_id, date_from=None, date_to=None):
        """统计区间内的收入合计、支出合计、笔数。"""
        sql = ("SELECT "
               "COALESCE(SUM(CASE WHEN kind = 'income'  THEN amount ELSE 0 END), 0) AS income, "
               "COALESCE(SUM(CASE WHEN kind = 'expense' THEN amount ELSE 0 END), 0) AS expense, "
               "COUNT(*) AS cnt "
               "FROM records WHERE user_id = ?")
        params = [user_id]
        if date_from:
            sql += " AND day >= ?"
            params.append(date_from)
        if date_to:
            sql += " AND day <= ?"
            params.append(date_to)
        row = self.conn.execute(sql, params).fetchone()
        income = round(row["income"], 2)
        expense = round(row["expense"], 2)
        return {"income": income, "expense": expense, "count": row["cnt"],
                "balance": round(income - expense, 2)}

    def category_stats(self, user_id, kind, date_from=None, date_to=None):
        """按分类汇总金额，从大到小排序，用于排行和饼图。"""
        sql = ("SELECT c.id, c.name, COALESCE(SUM(r.amount), 0) AS total, COUNT(*) AS cnt "
               "FROM records r JOIN categories c ON c.id = r.category_id "
               "WHERE r.user_id = ? AND r.kind = ?")
        params = [user_id, kind]
        if date_from:
            sql += " AND r.day >= ?"
            params.append(date_from)
        if date_to:
            sql += " AND r.day <= ?"
            params.append(date_to)
        sql += " GROUP BY c.id, c.name ORDER BY total DESC"
        return [dict(r) for r in self.conn.execute(sql, params).fetchall()]

    def monthly_trend(self, user_id, months=6, end_ym=None):
        """
        近 N 个月的收支趋势。
        返回列表，每项：{"month": "2026-07", "income": 100, "expense": 50}
        """
        months_list = month_range(months, end_ym)
        result = []
        for ym in months_list:
            row = self.conn.execute(
                "SELECT "
                "COALESCE(SUM(CASE WHEN kind = 'income'  THEN amount ELSE 0 END), 0) AS income, "
                "COALESCE(SUM(CASE WHEN kind = 'expense' THEN amount ELSE 0 END), 0) AS expense "
                "FROM records WHERE user_id = ? AND substr(day, 1, 7) = ?",
                (user_id, ym),
            ).fetchone()
            result.append({
                "month": ym,
                "income": round(row["income"], 2),
                "expense": round(row["expense"], 2),
            })
        return result

    def months_with_data(self, user_id):
        """列出有账单的月份，从新到旧，用于月份下拉框。"""
        rows = self.conn.execute(
            "SELECT DISTINCT substr(day, 1, 7) AS ym FROM records "
            "WHERE user_id = ? ORDER BY ym DESC",
            (user_id,),
        ).fetchall()
        return [r["ym"] for r in rows]

    def close(self):
        """关闭数据库连接（程序退出时调用）"""
        try:
            self.conn.close()
        except Exception:
            pass


# ----------------------------------------------------------------------
# 日期小工具（放在模块里，界面层也能直接复用）
# ----------------------------------------------------------------------
def month_range(months=6, end_ym=None):
    """返回最近 N 个月的 'YYYY-MM' 列表（按时间正序）。"""
    if end_ym:
        year, month = int(end_ym[:4]), int(end_ym[5:7])
    else:
        today = datetime.now()
        year, month = today.year, today.month

    out = []
    for _ in range(months):
        out.append("%04d-%02d" % (year, month))
        month -= 1
        if month == 0:
            month = 12
            year -= 1
    out.reverse()
    return out


def month_bounds(ym):
    """'2026-12' -> ('2026-12-01', '2026-12-31')"""
    year, month = int(ym[:4]), int(ym[5:7])
    first = "%04d-%02d-01" % (year, month)
    if month == 12:
        last = "%04d-12-31" % year
    else:
        # 下个月 1 号减一天 = 本月最后一天
        from datetime import date, timedelta
        last = (date(year, month + 1, 1) - timedelta(days=1)).strftime("%Y-%m-%d")
    return first, last
