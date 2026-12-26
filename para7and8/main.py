import argparse
import sys

from alerts import print_alerts
from db import DB_PATH, Database
from load_data import collect
from report import build_report

MENU = """
відстеження цін 
1. перевірити ціни
2. показати товари
3. сповіщення про падіння цін
4. створити звіт
0. вихід"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default=DB_PATH, help="файл бази даних")
    db = Database(parser.parse_args().db)

    if db.find_drops():
        print_alerts(db.find_drops())

    while True:
        print(MENU)
        choice = input(" ").strip()
        if choice == "1":
            if db.save_check(collect()):
                print_alerts(db.find_drops())
            else:
                print("не вдалось отримати ціни")
        elif choice == "2":
            for title, price, currency in db.conn.execute(
                    "SELECT title, price, currency FROM products ORDER BY title"):
                print(f"{title[:40]:40} {currency}{price:>7.2f}")
        elif choice == "3":
            if db.checks_count() < 2:
                print("для порівняння потрібні щонайменше дві перевірки")
            else:
                print_alerts(db.find_drops())
        elif choice == "4":
            print("звіт збережено:", build_report(db))
        elif choice == "5":
            rows = db.conn.execute("SELECT id,title,currency,price FROM products ORDER BY title").fetchall()
            for pid,title,currency,price in rows:
                print(f"{pid}: {title} — {currency}{price:.2f}")
            try:
                db.watch(int(input("ID товару для спостереження: ")))
                print("товар додано до списку")
            except (ValueError, Exception) as error:
                print(f"не вдалося додати товар: {error}")
        elif choice == "6":
            rows = db.watched()
            if not rows:
                print("список спостереження порожній")
            for pid,title,currency,last_price,previous_price in rows:
                price = "—" if last_price is None else f"{currency}{last_price:.2f}"
                change = ""
                if last_price is not None and previous_price is not None and last_price < previous_price:
                    pct = (previous_price-last_price)/previous_price*100
                    change = f" | ціна впала на {pct:.1f}%"
                print(f"{pid}: {title} — {price}{change}")
            remove = input("ID для видалення (Enter — залишити): ").strip()
            if remove:
                try:
                    db.unwatch(int(remove))
                    print("Товар видалено зі списку.")
                except ValueError:
                    print("Некоректний ID.")
        elif choice == "0":
            break
        else:
            print("Невідомий пункт меню.")
    db.close()


if __name__ == "__main__":
    main()
