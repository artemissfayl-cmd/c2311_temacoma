import sys
from pathlib import Path

from alerts import format_drop
from db import DB_PATH, Database

REPORT_PATH = "report.md"


def build_report(db, path=REPORT_PATH):
    total, average = db.conn.execute(
        "SELECT COUNT(*), ROUND(AVG(price), 2) FROM products").fetchone()
    lines = ["# Звіт", "", f"- Всього товарів: {total}",
             f"- Середня ціна: {average if average is not None else '—'}",
             "", " Падіння цін", ""]
    drops = db.find_drops()
    if db.checks_count() < 2:
        lines.append("Недостатньо даних: потрібні дві перевірки.")
    elif not drops:
        lines.append("Падіння цін не виявлено.")
    else:
        lines.extend(f"- {format_drop(p)}" for p in drops)
    lines.extend(["", " Товари зі списку спостереження", ""])
    watched = db.watched()
    if not watched:
        lines.append("Список спостереження порожній.")
    else:
        for _id, title, currency, last_price, previous_price in watched:
            price = "—" if last_price is None else f"{currency}{last_price:.2f}"
            detail = ""
            if last_price is not None and previous_price is not None and previous_price > 0 and last_price < previous_price:
                pct = (previous_price-last_price)/previous_price*100
                detail = f" (падіння {pct:.1f}%)"
            lines.append(f"- {title}: {price}{detail}")
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


if __name__ == "__main__":
    database = Database(sys.argv[1] if len(sys.argv) > 1 else DB_PATH)
    print("Звіт збережено:", build_report(database))
    database.close()
