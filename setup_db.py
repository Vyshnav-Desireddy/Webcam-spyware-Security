import sqlite3

# Connect to database (creates if not exists)
conn = sqlite3.connect('login_logs.db')
cursor = conn.cursor()

# Create table
cursor.execute('''
CREATE TABLE IF NOT EXISTS login_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT,
    status TEXT,
    timestamp TEXT,
    facial_recognition TEXT
)
''')

conn.commit()
conn.close()

print("Database and table setup complete.")
