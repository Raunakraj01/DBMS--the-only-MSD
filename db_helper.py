import sqlite3

def connect():
    return sqlite3.connect("reservation.db")


# ---------------- REGISTER ----------------
def register_user(username, password):
    conn = connect()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username,password) VALUES (?,?)", (username,password))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


# ---------------- LOGIN ----------------
def login_user(username, password):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
    user = cursor.fetchone()
    conn.close()
    return user


# ---------------- VEHICLES ----------------
def get_vehicles():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vehicles")
    data = cursor.fetchall()
    conn.close()
    return data


# ---------------- BOOK TICKET ----------------
def book_ticket(user_id, vehicle_id, seat):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM bookings WHERE vehicle_id=? AND seat_number=?", (vehicle_id,seat))
    if cursor.fetchone():
        conn.close()
        return False

    cursor.execute("INSERT INTO bookings (user_id,vehicle_id,seat_number) VALUES (?,?,?)",
                   (user_id,vehicle_id,seat))
    conn.commit()
    conn.close()
    return True


# ---------------- USER BOOKINGS ----------------
def get_user_bookings(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT b.booking_id, v.name, v.type, b.seat_number
    FROM bookings b
    JOIN vehicles v ON b.vehicle_id = v.vehicle_id
    WHERE b.user_id=?
    """, (user_id,))

    data = cursor.fetchall()
    conn.close()
    return data


# ---------------- GET SINGLE BOOKING (NEW 🔥) ----------------
def get_booking_by_id(booking_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT b.booking_id, v.name, v.type, b.seat_number
    FROM bookings b
    JOIN vehicles v ON b.vehicle_id = v.vehicle_id
    WHERE b.booking_id=?
    """, (booking_id,))

    data = cursor.fetchone()
    conn.close()
    return data


# ---------------- SEATS ----------------
def get_booked_seats(vehicle_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT seat_number FROM bookings WHERE vehicle_id=?", (vehicle_id,))
    seats = [row[0] for row in cursor.fetchall()]
    conn.close()
    return seats


# ---------------- CANCEL ----------------
def cancel_booking(booking_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM bookings WHERE booking_id=?", (booking_id,))
    booking = cursor.fetchone()

    if not booking:
        conn.close()
        return False

    cursor.execute("DELETE FROM bookings WHERE booking_id=?", (booking_id,))
    conn.commit()
    conn.close()
    return True


# ---------------- SEARCH ----------------
def search_vehicles(vehicle_type):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM vehicles WHERE type LIKE ?", ('%' + vehicle_type + '%',))
    data = cursor.fetchall()

    conn.close()
    return data


# ---------------- ADMIN: ADD VEHICLE (NEW 🔥) ----------------
def add_vehicle(name, type_, seats, price):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("INSERT INTO vehicles (name,type,seats,price) VALUES (?,?,?,?)",
                   (name, type_, seats, price))

    conn.commit()
    conn.close()


# ---------------- ADMIN: DELETE VEHICLE (NEW 🔥) ----------------
def delete_vehicle(vehicle_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM vehicles WHERE vehicle_id=?", (vehicle_id,))
    conn.commit()
    conn.close()


# ---------------- ADMIN: ALL BOOKINGS (NEW 🔥) ----------------
def get_all_bookings():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT b.booking_id, u.username, v.name, b.seat_number
    FROM bookings b
    JOIN users u ON b.user_id = u.user_id
    JOIN vehicles v ON b.vehicle_id = v.vehicle_id
    """)

    data = cursor.fetchall()
    conn.close()
    return data


# ---------------- ANALYTICS ----------------
def get_total_bookings():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM bookings")
    total = cursor.fetchone()[0]
    conn.close()
    return total


def get_total_revenue():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT SUM(v.price)
    FROM bookings b
    JOIN vehicles v ON b.vehicle_id = v.vehicle_id
    """)

    result = cursor.fetchone()[0]
    conn.close()
    return result if result else 0