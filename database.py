import sqlite3

conn = sqlite3.connect("reservation.db")
cursor = conn.cursor()

# ---------------- USERS ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# ---------------- VEHICLES ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS vehicles (
    vehicle_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    type TEXT,
    seats INTEGER,
    price INTEGER
)
""")

# ---------------- BOOKINGS ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    vehicle_id INTEGER,
    seat_number INTEGER
)
""")

# ---------------- ROUTES ----------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS routes (
    route_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT,
    destination TEXT
)
""")

# ---------------- SAMPLE DATA ----------------
cursor.execute("INSERT OR IGNORE INTO vehicles VALUES (1,'Bus A','AC',40,500)")
cursor.execute("INSERT OR IGNORE INTO vehicles VALUES (2,'Train X','Sleeper',100,300)")

cursor.execute("INSERT OR IGNORE INTO routes VALUES (1,'Delhi','Jaipur')")
cursor.execute("INSERT OR IGNORE INTO routes VALUES (2,'Patna','Delhi')")

# ---------------- SAVE & CLOSE ----------------
conn.commit()
conn.close()

print("Database setup complete ✅")