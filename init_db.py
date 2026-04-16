import sqlite3

conn = sqlite3.connect('database.db')
cursor = conn.cursor()

# Rooms
cursor.execute("""
CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT
)
""")

# Schedule
cursor.execute("""
CREATE TABLE IF NOT EXISTS schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_id INTEGER,
    start_time TEXT,
    end_time TEXT,
    subject TEXT,
    booked_by TEXT
)
""")

# Users
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

# RESET
cursor.execute("DELETE FROM rooms")
cursor.execute("DELETE FROM schedule")
cursor.execute("DELETE FROM users")

# Insert Rooms
for i in range(1, 12):
    name = f"APJ-{i}" if i < 11 else "Auditorium"
    cursor.execute("INSERT INTO rooms (name) VALUES (?)", (name,))

# Admin user
cursor.execute("""
INSERT INTO users (username, password, role)
VALUES ('sourav@gmail.com', 'admin123', 'admin')
""")

conn.commit()
conn.close()

print("✅ Database Ready")