from db import connect, create_table

conn = connect()
create_table(conn)
cur = conn.cursor()

print('всього товарів: ', cur.execute(
    'SELECT COUNT(*) FROM products'
).fetchone()[0])

print('середня ціна: ', cur.execute(
    'SELECT ROUND(AVG(price), 2) FROM products'
).fetchone()[0])

print('кількість книжок кожного рейтингу:')
for row in cur.execute("""
    SELECT rating, COUNT(*)
    FROM products
    WHERE source='books'
    GROUP BY rating
    ORDER BY rating
"""):
    print('   ', row)

conn.close()
