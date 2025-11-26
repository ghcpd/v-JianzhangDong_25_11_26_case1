import sqlite3
import os

DB_FILE = os.getenv("DB_FILE", "user.db")

def setup_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute('DROP TABLE IF EXISTS users')
    cur.execute('CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT)')
    cur.execute('INSERT INTO users (name, email) VALUES (?, ?)', ('alice', 'alice@example.com'))
    cur.execute('INSERT INTO users (name, email) VALUES (?, ?)', ('bob', 'bob@example.com'))
    conn.commit()
    conn.close()

if __name__ == '__main__':
    setup_db()
