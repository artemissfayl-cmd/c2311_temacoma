import sqlite3
import matplotlib.pyplot as plt

def build_charts(db_path="deals.db", output="charts.png"):
    conn = sqlite3.connect(db_path)
    totals = conn.execute("SELECT source, AVG(price) FROM products GROUP BY source ORDER BY source").fetchall()
    ratings = conn.execute("""SELECT rating, AVG(price) FROM products
                              WHERE source='books' AND rating IS NOT NULL
                              GROUP BY rating ORDER BY rating""").fetchall()
    counts = conn.execute("""SELECT rating, COUNT(*) FROM products
                             WHERE source='books' AND rating IS NOT NULL
                             GROUP BY rating ORDER BY rating""").fetchall()
    conn.close()
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    axes[0].bar([r[0] for r in totals], [r[1] for r in totals])
    axes[0].set_title("Середня ціна за джерелом")
    axes[1].bar([str(r[0]) for r in counts], [r[1] for r in counts])
    axes[1].set_title("Кількість книжок за рейтингом")
    axes[2].plot([r[0] for r in ratings], [r[1] for r in ratings], marker="o")
    axes[2].set_title("Середня ціна книжок за рейтингом")
    axes[2].set_xlabel("Рейтинг")
    axes[2].set_ylabel("Середня ціна (£)")
    fig.tight_layout()
    fig.savefig(output)
    plt.close(fig)
    return output

if __name__ == "__main__":
    print("Графіки збережено:", build_charts())
