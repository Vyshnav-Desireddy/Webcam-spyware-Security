import sqlite3

conn = sqlite3.connect('login_logs.db')
cursor = conn.cursor()

cursor.execute("SELECT * FROM login_attempts")
rows = cursor.fetchall()

for row in rows:
    print(row)

conn.close()
