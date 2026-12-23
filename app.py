import os
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-development-key")

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "hotel_management"),
    )

def query(sql, params=(), fetch=True):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        if fetch:
            result = cur.fetchall()
            conn.commit()
            return result
        conn.commit()
        return cur.lastrowid
    finally:
        cur.close()
        conn.close()

@app.route("/")
def dashboard():
    try:
        rooms = query("SELECT COUNT(*) AS total FROM rooms")[0]["total"]
        available = query("SELECT COUNT(*) AS total FROM rooms WHERE status='Available'")[0]["total"]
        guests = query("SELECT COUNT(*) AS total FROM guests")[0]["total"]
        bookings = query("SELECT COUNT(*) AS total FROM bookings WHERE status='Booked'")[0]["total"]
        recent = query("""SELECT b.id, g.name AS guest, r.room_number, b.check_in, b.check_out, b.status
                          FROM bookings b JOIN guests g ON b.guest_id=g.id
                          JOIN rooms r ON b.room_id=r.id ORDER BY b.id DESC LIMIT 5""")
    except Error as e:
        flash(f"Database connection issue: {e}. Set your MySQL details and run schema.sql.", "error")
        rooms = available = guests = bookings = 0
        recent = []
    return render_template("dashboard.html", rooms=rooms, available=available,
                           guests=guests, bookings=bookings, recent=recent)

@app.route("/rooms")
def rooms():
    try:
        rows = query("SELECT * FROM rooms ORDER BY room_number")
    except Error as e:
        rows = []
        flash(str(e), "error")
    return render_template("rooms.html", rooms=rows)

@app.route("/rooms/add", methods=["POST"])
def add_room():
    try:
        query("INSERT INTO rooms (room_number, room_type, price, status) VALUES (%s,%s,%s,'Available')",
              (request.form["room_number"], request.form["room_type"], request.form["price"]), fetch=False)
        flash("Room added.", "success")
    except Error as e:
        flash(f"Could not add room: {e}", "error")
    return redirect(url_for("rooms"))

@app.route("/guests")
def guests():
    try:
        rows = query("SELECT * FROM guests ORDER BY id DESC")
    except Error as e:
        rows = []
        flash(str(e), "error")
    return render_template("guests.html", guests=rows)

@app.route("/guests/add", methods=["POST"])
def add_guest():
    try:
        query("INSERT INTO guests (name, email, phone) VALUES (%s,%s,%s)",
              (request.form["name"], request.form["email"], request.form["phone"]), fetch=False)
        flash("Guest added.", "success")
    except Error as e:
        flash(f"Could not add guest: {e}", "error")
    return redirect(url_for("guests"))

@app.route("/bookings")
def bookings():
    try:
        rows = query("""SELECT b.*, g.name AS guest, r.room_number FROM bookings b
                        JOIN guests g ON b.guest_id=g.id JOIN rooms r ON b.room_id=r.id
                        ORDER BY b.id DESC""")
        guest_list = query("SELECT id, name FROM guests ORDER BY name")
        room_list = query("SELECT id, room_number, price FROM rooms WHERE status='Available' ORDER BY room_number")
    except Error as e:
        rows = guest_list = room_list = []
        flash(str(e), "error")
    return render_template("bookings.html", bookings=rows, guests=guest_list, rooms=room_list)

@app.route("/bookings/add", methods=["POST"])
def add_booking():
    check_in, check_out = request.form["check_in"], request.form["check_out"]
    if check_out <= check_in:
        flash("Check-out must be after check-in.", "error")
        return redirect(url_for("bookings"))
    conn = get_db()
    cur = conn.cursor()
    try:
        cur.execute("SELECT status FROM rooms WHERE id=%s FOR UPDATE", (request.form["room_id"],))
        room = cur.fetchone()
        if not room or room[0] != "Available":
            flash("That room is no longer available.", "error")
            return redirect(url_for("bookings"))
        cur.execute("""INSERT INTO bookings (guest_id, room_id, check_in, check_out, status)
                       VALUES (%s,%s,%s,%s,'Booked')""",
                    (request.form["guest_id"], request.form["room_id"], check_in, check_out))
        cur.execute("UPDATE rooms SET status='Booked' WHERE id=%s", (request.form["room_id"],))
        conn.commit()
        flash("Booking created.", "success")
    except Error as e:
        conn.rollback()
        flash(f"Could not create booking: {e}", "error")
    finally:
        cur.close()
        conn.close()
    return redirect(url_for("bookings"))

@app.route("/bookings/<int:booking_id>/checkout", methods=["POST"])
def checkout(booking_id):
    try:
        booking = query("SELECT room_id FROM bookings WHERE id=%s AND status='Booked'", (booking_id,))
        if booking:
            query("UPDATE bookings SET status='Checked Out' WHERE id=%s", (booking_id,), fetch=False)
            query("UPDATE rooms SET status='Available' WHERE id=%s", (booking[0]["room_id"],), fetch=False)
            flash("Guest checked out and room marked available.", "success")
        else:
            flash("Active booking not found.", "error")
    except Error as e:
        flash(str(e), "error")
    return redirect(url_for("bookings"))

@app.route("/services")
def services():
    try:
        housekeeping = query("SELECT * FROM housekeeping ORDER BY id DESC")
        orders = query("SELECT * FROM restaurant_orders ORDER BY id DESC")
    except Error as e:
        housekeeping = orders = []
        flash(str(e), "error")
    return render_template("services.html", housekeeping=housekeeping, orders=orders)

@app.route("/services/housekeeping", methods=["POST"])
def add_housekeeping():
    try:
        query("INSERT INTO housekeeping (room_number, task, status) VALUES (%s,%s,'Pending')",
              (request.form["room_number"], request.form["task"]), fetch=False)
        flash("Housekeeping task added.", "success")
    except Error as e:
        flash(str(e), "error")
    return redirect(url_for("services"))

@app.route("/services/order", methods=["POST"])
def add_order():
    try:
        query("INSERT INTO restaurant_orders (guest_name, item, quantity, amount, status) VALUES (%s,%s,%s,%s,'New')",
              (request.form["guest_name"], request.form["item"], request.form["quantity"], request.form["amount"]), fetch=False)
        flash("Restaurant order recorded.", "success")
    except Error as e:
        flash(str(e), "error")
    return redirect(url_for("services"))

@app.route("/staff")
def staff():
    try:
        rows = query("SELECT * FROM staff ORDER BY name")
    except Error as e:
        rows = []
        flash(str(e), "error")
    return render_template("staff.html", staff=rows)

@app.route("/staff/add", methods=["POST"])
def add_staff():
    try:
        query("INSERT INTO staff (name, role, phone) VALUES (%s,%s,%s)",
              (request.form["name"], request.form["role"], request.form["phone"]), fetch=False)
        flash("Staff member added.", "success")
    except Error as e:
        flash(str(e), "error")
    return redirect(url_for("staff"))

@app.route("/billing")
def billing():
    try:
        rows = query("""SELECT b.id, g.name AS guest, r.room_number, r.price,
                        DATEDIFF(b.check_out,b.check_in) AS nights,
                        (DATEDIFF(b.check_out,b.check_in)*r.price) AS total,
                        b.status FROM bookings b JOIN guests g ON b.guest_id=g.id
                        JOIN rooms r ON b.room_id=r.id ORDER BY b.id DESC""")
    except Error as e:
        rows = []
        flash(str(e), "error")
    return render_template("billing.html", bills=rows)

if __name__ == "__main__":
    app.run(debug=True)
