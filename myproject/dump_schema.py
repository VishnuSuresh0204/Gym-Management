import sqlite3

def dump_schema():
    conn = sqlite3.connect('db.sqlite3')
    cursor = conn.cursor()
    cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    for name, sql in tables:
        print(f"Table: {name}")
        print(f"SQL: {sql}")
        print("-" * 40)
    conn.close()

if __name__ == "__main__":
    dump_schema()
