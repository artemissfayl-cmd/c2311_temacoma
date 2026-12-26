import sqlite3
from datetime import datetime

from product import Product

DB_PATH = "deals.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS products(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    price REAL NOT NULL,
    currency TEXT,
    old_price REAL,
    rating REAL,
    source TEXT
);
CREATE TABLE IF NOT EXISTS checks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    checked_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS price_history(
    check_id INTEGER NOT NULL REFERENCES checks(id),
    title TEXT NOT NULL,
    source TEXT NOT NULL,
    price REAL NOT NULL,
    currency TEXT,
    PRIMARY KEY (check_id, source, title)
);
CREATE TABLE IF NOT EXISTS watchlist(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    added_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(product_id)
);
"""

def connect(path=DB_PATH):
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def create_table(conn):
    conn.executescript(SCHEMA)
    conn.commit()

def save_products(conn, products):
    count = 0
    for p in products:
        row = conn.execute(
            "SELECT id FROM products WHERE title=? AND source=? ORDER BY id LIMIT 1",
            (p.title, p.source)
        ).fetchone()
        if row:
            conn.execute(
                "UPDATE products SET price=?, currency=?, old_price=?, rating=? WHERE id=?",
                (p.price, p.currency, p.old_price, p.rating, row[0])
            )
        else:
            conn.execute(
                "INSERT INTO products(title,price,currency,old_price,rating,source) VALUES(?,?,?,?,?,?)",
                (p.title,p.price,p.currency,p.old_price,p.rating,p.source)
            )
        count += 1
    conn.commit()
    return count

class Database:
    def __init__(self, path=DB_PATH):
        self.conn = connect(path)
        create_table(self.conn)

    def save_check(self, products, checked_at=None):
        if not products:
            return 0
        checked_at = checked_at or datetime.now().isoformat(sep=" ", timespec="seconds")
        with self.conn:
            check_id = self.conn.execute(
                "INSERT INTO checks(checked_at) VALUES(?)", (checked_at,)
            ).lastrowid
            self.conn.executemany(
                "INSERT OR REPLACE INTO price_history VALUES(?, ?, ?, ?, ?)",
                [(check_id,p.title,p.source,p.price,p.currency) for p in products]
            )
            save_products(self.conn, products)
        return len(products)

    def checks_count(self):
        return self.conn.execute("SELECT COUNT(*) FROM checks").fetchone()[0]

    def find_drops(self):
        ids = [r[0] for r in self.conn.execute("SELECT id FROM checks ORDER BY id DESC LIMIT 2")]
        if len(ids) < 2:
            return []
        new_id, old_id = ids
        rows = self.conn.execute("""
            SELECT n.title,n.price,n.source,n.currency,o.price
            FROM price_history n JOIN price_history o
              ON o.title=n.title AND o.source=n.source
            WHERE n.check_id=? AND o.check_id=?
        """, (new_id,old_id))
        drops=[]
        for title,price,source,currency,old_price in rows:
            p=Product(title,price,source,old_price=old_price,currency=currency)
            if p.price_drop(old_price)>0:
                drops.append(p)
        return sorted(drops,key=lambda p:p.price_drop(p.old_price),reverse=True)

    def watch(self, product_id):
        self.conn.execute(
            "INSERT OR IGNORE INTO watchlist(product_id,added_at) VALUES(?,?)",
            (product_id, datetime.now().isoformat(sep=" ",timespec="seconds"))
        )
        self.conn.commit()

    def unwatch(self, product_id):
        self.conn.execute("DELETE FROM watchlist WHERE product_id=?", (product_id,))
        self.conn.commit()

    def watched(self):
        return self.conn.execute("""
            SELECT p.id,p.title,p.currency,
                   (SELECT ph.price FROM price_history ph
                    WHERE ph.title=p.title AND ph.source=p.source
                    ORDER BY ph.check_id DESC LIMIT 1) AS last_price,
                   (SELECT ph.price FROM price_history ph
                    WHERE ph.title=p.title AND ph.source=p.source
                    ORDER BY ph.check_id DESC LIMIT 1 OFFSET 1) AS previous_price
            FROM watchlist w JOIN products p ON p.id=w.product_id
            ORDER BY w.added_at DESC
        """).fetchall()

    def close(self):
        self.conn.close()


def safe_search(conn, word=None, source=None, max_price=None):
    """Пошук товарів з необов'язковими параметрами без SQL-ін'єкцій."""
    conditions = []
    params = []

    if word is not None:
        conditions.append("title LIKE ?")
        params.append(f"%{word}%")
    if source is not None:
        conditions.append("source = ?")
        params.append(source)
    if max_price is not None:
        conditions.append("price <= ?")
        params.append(max_price)

    query = "SELECT id, title, price, currency, source FROM products"
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY title"
    return conn.execute(query, params).fetchall()


def apply_discount(conn, source, percent):
    """Знижує ціни товарів вказаного джерела та повертає кількість змін."""
    if not 0 <= percent <= 100:
        raise ValueError("Відсоток знижки має бути від 0 до 100.")

    cursor = conn.execute(
        "UPDATE products SET price = price * (1 - ? / 100.0) WHERE source = ?",
        (percent, source),
    )
    conn.commit()
    return cursor.rowcount
