from tkinter import *
from tkinter import messagebox
import db_helper
import datetime

# ----------- GLOBALS -----------
current_user = None

BG_COLOR = "#1e1e2f"
CARD_COLOR = "#2c2c3e"
BTN_COLOR = "#4CAF50"
BTN_HOVER = "#45a049"
TEXT_COLOR = "#ffffff"

FONT_MAIN = ("Segoe UI", 11)
FONT_TITLE = ("Segoe UI", 18, "bold")

# ----------- UI HELPERS -----------
def on_enter(e):
    e.widget['background'] = BTN_HOVER

def on_leave(e):
    e.widget['background'] = BTN_COLOR

def create_button(parent, text, command):
    btn = Button(parent, text=text, command=command,
                 bg=BTN_COLOR, fg="white",
                 font=FONT_MAIN, width=22, height=2,
                 bd=0, relief="flat", cursor="hand2")
    btn.bind("<Enter>", on_enter)
    btn.bind("<Leave>", on_leave)
    return btn

def create_input(parent, label_text, show=None):
    frame = Frame(parent, bg=CARD_COLOR)
    frame.pack(pady=10, fill="x")

    Label(frame, text=label_text, bg=CARD_COLOR,
          fg="white").pack(anchor="w")

    entry = Entry(frame, show=show)
    entry.pack(fill="x", ipady=6)

    return entry

# ---------------- LOGIN ----------------
def login():
    def do_login():
        global current_user
        user = db_helper.login_user(user_entry.get(), pass_entry.get())
        if user:
            current_user = user[0]
            messagebox.showinfo("Success", "Login Successful")
            win.destroy()
        else:
            messagebox.showerror("Error", "Invalid Credentials")

    win = Toplevel(root)
    win.title("Login")
    win.geometry("350x350")
    win.configure(bg=BG_COLOR)

    card = Frame(win, bg=CARD_COLOR, padx=25, pady=25)
    card.pack(expand=True)

    Label(card, text="🔐 Login",
          font=("Segoe UI", 18, "bold"),
          bg=CARD_COLOR, fg="white").pack(pady=15)

    user_entry = create_input(card, "Username")
    pass_entry = create_input(card, "Password", show="*")

    create_button(card, "Login", do_login).pack(pady=20)

# ---------------- REGISTER ----------------
def register():
    def do_register():
        if db_helper.register_user(user_entry.get(), pass_entry.get()):
            messagebox.showinfo("Success", "Registered!")
            win.destroy()
        else:
            messagebox.showerror("Error", "User exists")

    win = Toplevel(root)
    win.title("Register")
    win.geometry("350x350")
    win.configure(bg=BG_COLOR)

    card = Frame(win, bg=CARD_COLOR, padx=25, pady=25)
    card.pack(expand=True)

    Label(card, text="📝 Create Account",
          font=("Segoe UI", 18, "bold"),
          bg=CARD_COLOR, fg="white").pack(pady=15)

    user_entry = create_input(card, "Username")
    pass_entry = create_input(card, "Password", show="*")

    create_button(card, "Register", do_register).pack(pady=20)

# ---------------- VIEW VEHICLES ----------------
def view_vehicles():
    data = db_helper.get_vehicles()

    win = Toplevel(root)
    win.title("Vehicles")
    win.geometry("450x500")
    win.configure(bg=BG_COLOR)

    Label(win, text="🚌 Available Vehicles",
          font=FONT_TITLE, bg=BG_COLOR, fg="white").pack(pady=15)

    container = Frame(win, bg=BG_COLOR)
    container.pack(fill="both", expand=True)

    for row in data:
        card = Frame(container, bg=CARD_COLOR, padx=15, pady=15)
        card.pack(pady=8, padx=10, fill="x")

        Label(card, text=f"{row[1]} (ID: {row[0]})",
              font=("Segoe UI", 13, "bold"),
              bg=CARD_COLOR, fg="white").pack(anchor="w")

        Label(card, text=f"Type: {row[2]} | Seats: {row[3]}",
              bg=CARD_COLOR, fg="#bbb").pack(anchor="w")

        Label(card, text=f"₹{row[4]}",
              font=("Segoe UI", 11, "bold"),
              bg=CARD_COLOR, fg=BTN_COLOR).pack(anchor="w")
        
# ---------------- TICKET ----------------
def generate_ticket(vehicle_id, seat):
    filename = f"ticket_{current_user}_{seat}.txt"

    with open(filename, "w") as f:
        f.write("===== TICKET =====\n")
        f.write(f"User ID: {current_user}\n")
        f.write(f"Vehicle ID: {vehicle_id}\n")
        f.write(f"Seat: {seat}\n")
        f.write(f"Time: {datetime.datetime.now()}\n")

    messagebox.showinfo("Ticket", f"Saved as {filename}")

# ---------------- BOOK ----------------
def book():
    if not current_user:
        messagebox.showerror("Error", "Login first!")
        return

    def load_seats():
        try:
            vehicle_id = int(vehicle_entry.get())
        except:
            messagebox.showerror("Error", "Enter valid Vehicle ID")
            return

        booked = db_helper.get_booked_seats(vehicle_id)

        for widget in seat_frame.winfo_children():
            widget.destroy()

        # Header
        Label(seat_frame, text="Select Your Seat",
              font=("Segoe UI", 12, "bold"),
              bg=CARD_COLOR, fg="white").grid(row=0, column=0, columnspan=5, pady=10)

        # Legend
        Label(seat_frame, text="🟢 Available   🔴 Booked",
              bg=CARD_COLOR, fg="#ccc").grid(row=1, column=0, columnspan=5, pady=5)

        # Seats Grid
        for i in range(1, 21):
            color = "#e74c3c" if i in booked else "#2ecc71"

            btn = Button(
                seat_frame,
                text=str(i),
                bg=color,
                fg="white",
                width=4,
                height=2,
                relief="flat",
                font=("Segoe UI", 10, "bold"),
                cursor="hand2",
                command=lambda s=i: select_seat(s, vehicle_id)
            )
            btn.grid(row=(i-1)//5 + 2, column=(i-1)%5, padx=6, pady=6)

    def select_seat(seat, vehicle_id):
        success = db_helper.book_ticket(current_user, vehicle_id, seat)

        if success:
            messagebox.showinfo("Success", f"Seat {seat} booked successfully!")
            generate_ticket(vehicle_id, seat)
            load_seats()
        else:
            messagebox.showerror("Error", "Seat already booked!")

    # ---------------- UI ----------------
    win = Toplevel(root)
    win.title("Book Ticket")
    win.geometry("420x500")
    win.configure(bg=BG_COLOR)

    card = Frame(win, bg=CARD_COLOR, padx=20, pady=20)
    card.pack(pady=10, padx=10, fill="both", expand=True)

    Label(card, text="🎟️ Book Your Ticket",
          font=FONT_TITLE, bg=CARD_COLOR, fg="white").pack(pady=10)

    vehicle_entry = create_input(card, "Enter Vehicle ID")

    create_button(card, "Load Seats", load_seats).pack(pady=10)

    seat_frame = Frame(card, bg=CARD_COLOR)
    seat_frame.pack(pady=10)

# ---------------- MY BOOKINGS ----------------
def my_bookings():
    if not current_user:
        messagebox.showerror("Error", "Login first!")
        return

    data = db_helper.get_user_bookings(current_user)

    win = Toplevel(root)
    win.title("My Bookings")
    win.configure(bg=BG_COLOR)

    Label(win, text="📄 My Bookings",
          font=FONT_TITLE, bg=BG_COLOR, fg="white").pack(pady=10)

    for row in data:
        card = Frame(win, bg=CARD_COLOR, padx=10, pady=10)
        card.pack(pady=5, padx=10, fill="x")

        Label(card, text=f"Booking ID: {row[0]}",
              bg=CARD_COLOR, fg="white").pack(anchor="w")

        Label(card, text=f"{row[1]} | Seat {row[3]}",
              bg=CARD_COLOR, fg="#ccc").pack(anchor="w")

# ---------------- CANCEL ----------------
def cancel():
    def fetch():
        booking = db_helper.get_booking_by_id(int(entry.get()))
        if booking:
            info.config(text=f"{booking[1]} | Seat {booking[3]}")
        else:
            info.config(text="Booking not found")

    def do_cancel():
        if db_helper.cancel_booking(int(entry.get())):
            messagebox.showinfo("Success", "Cancelled")
        else:
            messagebox.showerror("Error", "Invalid ID")

    win = Toplevel(root)
    win.configure(bg=BG_COLOR)

    card = Frame(win, bg=CARD_COLOR, padx=20, pady=20)
    card.pack(expand=True)

    Label(card, text="❌ Cancel Ticket",
          font=FONT_TITLE, bg=CARD_COLOR, fg="white").pack(pady=10)

    entry = create_input(card, "Booking ID")

    create_button(card, "Check", fetch).pack(pady=5)

    info = Label(card, text="", bg=CARD_COLOR, fg="#ccc")
    info.pack(pady=5)

    create_button(card, "Cancel Ticket", do_cancel).pack(pady=10)

# ---------------- ADMIN ----------------
def admin_panel():

    # ----------- ADMIN LOGIN FIRST -----------
    def check_admin():
        username = user_entry.get()
        password = pass_entry.get()

        if username == "xspidey47" and password == "raunak@7070":
            login_win.destroy()
            open_admin_panel()
        else:
            messagebox.showerror("Error", "Invalid Admin Credentials")

    # -------- LOGIN WINDOW --------
    login_win = Toplevel(root)
    login_win.title("Admin Login")
    login_win.geometry("350x320")
    login_win.configure(bg=BG_COLOR)

    card = Frame(login_win, bg=CARD_COLOR, padx=20, pady=20)
    card.pack(expand=True)

    Label(card, text="🔐 Admin Login",
          font=FONT_TITLE, bg=CARD_COLOR, fg="white").pack(pady=10)

    user_entry = create_input(card, "Admin Username")
    pass_entry = create_input(card, "Password", show="*")

    create_button(card, "Login", check_admin).pack(pady=15)


    # ----------- ACTUAL ADMIN PANEL -----------
    def open_admin_panel():

        # -------- ADD VEHICLE --------
        def add_vehicle():
            try:
                db_helper.add_vehicle(
                    name.get(),
                    type_.get(),
                    int(seats.get()),
                    int(price.get())
                )
                messagebox.showinfo("Success", "Vehicle Added 🚀")
            except:
                messagebox.showerror("Error", "Invalid Input")

        # -------- VIEW BOOKINGS --------
        def view_all_bookings():
            data = db_helper.get_all_bookings()

            view_win = Toplevel(root)
            view_win.title("All Bookings")
            view_win.geometry("500x500")
            view_win.configure(bg=BG_COLOR)

            Label(view_win, text="📊 All Bookings",
                  font=FONT_TITLE, bg=BG_COLOR, fg="white").pack(pady=10)

            container = Frame(view_win, bg=BG_COLOR)
            container.pack(fill="both", expand=True)

            for row in data:
                card = Frame(container, bg=CARD_COLOR, padx=10, pady=10)
                card.pack(pady=5, padx=10, fill="x")

                Label(card, text=f"Booking ID: {row[0]}",
                      bg=CARD_COLOR, fg="white",
                      font=("Segoe UI", 11, "bold")).pack(anchor="w")

                Label(card, text=f"User: {row[1]}",
                      bg=CARD_COLOR, fg="#ccc").pack(anchor="w")

                Label(card, text=f"{row[2]} | Seat {row[3]}",
                      bg=CARD_COLOR, fg="#ccc").pack(anchor="w")

        # -------- ANALYTICS --------
        def show_analytics():
            total = db_helper.get_total_bookings()
            revenue = db_helper.get_total_revenue()

            stats_win = Toplevel(root)
            stats_win.title("Analytics")
            stats_win.geometry("350x250")
            stats_win.configure(bg=BG_COLOR)

            card = Frame(stats_win, bg=CARD_COLOR, padx=20, pady=20)
            card.pack(expand=True)

            Label(card, text="📈 Analytics",
                  font=FONT_TITLE, bg=CARD_COLOR, fg="white").pack(pady=10)

            Label(card, text=f"Total Bookings: {total}",
                  bg=CARD_COLOR, fg="#ccc").pack(pady=5)

            Label(card, text=f"Revenue: ₹{revenue}",
                  bg=CARD_COLOR, fg=BTN_COLOR,
                  font=("Segoe UI", 12, "bold")).pack(pady=5)

        # -------- MAIN ADMIN WINDOW --------
        win = Toplevel(root)
        win.title("Admin Dashboard")
        win.geometry("450x600")
        win.configure(bg=BG_COLOR)

        Label(win, text="⚙️ Admin Dashboard",
              font=FONT_TITLE, bg=BG_COLOR, fg="white").pack(pady=15)

        # -------- ADD VEHICLE CARD --------
        add_card = Frame(win, bg=CARD_COLOR, padx=15, pady=15)
        add_card.pack(pady=10, padx=10, fill="x")

        Label(add_card, text="➕ Add Vehicle",
              font=("Segoe UI", 13, "bold"),
              bg=CARD_COLOR, fg="white").pack(anchor="w", pady=5)

        name = create_input(add_card, "Vehicle Name")
        type_ = create_input(add_card, "Type (AC/Sleeper)")
        seats = create_input(add_card, "Seats")
        price = create_input(add_card, "Price")

        create_button(add_card, "Add Vehicle", add_vehicle).pack(pady=10)

        # -------- ACTIONS CARD --------
        action_card = Frame(win, bg=CARD_COLOR, padx=15, pady=15)
        action_card.pack(pady=10, padx=10, fill="x")

        Label(action_card, text="📊 Actions",
              font=("Segoe UI", 13, "bold"),
              bg=CARD_COLOR, fg="white").pack(anchor="w", pady=5)

        create_button(action_card, "View All Bookings", view_all_bookings).pack(pady=5)
        create_button(action_card, "View Analytics", show_analytics).pack(pady=5)
# ---------------- LOGOUT ----------------
def logout():
    global current_user
    current_user = None
    messagebox.showinfo("Logout", "Logged out successfully 👋")
# ---------------- MAIN ----------------
root = Tk()
root.title("Reservation System")
root.geometry("420x550")
root.configure(bg=BG_COLOR)

Label(root, text="🚆 Reservation System",
      font=FONT_TITLE, fg=TEXT_COLOR, bg=BG_COLOR).pack(pady=20)

frame = Frame(root, bg=CARD_COLOR, padx=20, pady=20)
frame.pack(pady=10)

create_button(frame, "Login", login).pack(pady=5)
create_button(frame, "Register", register).pack(pady=5)
create_button(frame, "View Vehicles", view_vehicles).pack(pady=5)
create_button(frame, "Book Ticket", book).pack(pady=5)
create_button(frame, "My Bookings", my_bookings).pack(pady=5)
create_button(frame, "Cancel Ticket", cancel).pack(pady=5)
create_button(frame, "Admin Panel", admin_panel).pack(pady=5)
create_button(frame, "Logout", logout).pack(pady=5)

root.mainloop()