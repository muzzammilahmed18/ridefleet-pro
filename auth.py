# auth.py — Authentication + Portal Module (Priority 1 Upgraded)

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import execute_query, get_connection
from mysql.connector import Error
import functools

auth = Blueprint("auth", __name__)

# ─────────────────────────────────────────
# DECORATORS
# ─────────────────────────────────────────
def login_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("auth.login"))
        if session.get("role") != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated

# ─────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────
@auth.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template("login.html")

        users = execute_query(
            "SELECT * FROM users WHERE email=%s AND is_active=TRUE",
            (email,), fetch=True)

        if not users or not check_password_hash(users[0]["password_hash"], password):
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

        user = users[0]
        session.clear()
        session["user_id"]   = user["user_id"]
        session["full_name"] = user["full_name"]
        session["email"]     = user["email"]
        session["role"]      = user["role"]
        session["linked_id"] = user["linked_id"]
        session.permanent    = True

        flash(f"Welcome back, {user['full_name']}!", "success")

        if user["role"] == "admin":
            return redirect(url_for("dashboard"))
        elif user["role"] == "driver":
            # Check if driver is verified
            driver = execute_query("SELECT verified FROM drivers WHERE driver_id=%s", (user["linked_id"],), fetch=True)
            if driver and driver[0]['verified'] == 'approved':
                return redirect(url_for("auth.driver_portal"))
            elif driver and driver[0]['verified'] == 'pending':
                flash("Your account is pending admin approval. You will be notified once approved.", "warning")
                return redirect(url_for("driver_pending"))
            else:
                flash("Your registration was rejected. Please contact admin.", "danger")
                return redirect(url_for("auth.logout"))
        else:
            return redirect(url_for("auth.customer_portal"))

    return render_template("login.html")

# ─────────────────────────────────────────
# LOGOUT
# ─────────────────────────────────────────
@auth.route("/logout")
def logout():
    name = session.get("full_name", "")
    session.clear()
    flash(f"Goodbye, {name}! You have been logged out.", "info")
    return redirect(url_for("auth.login"))

# ─────────────────────────────────────────
# REGISTER CUSTOMER
# ─────────────────────────────────────────
@auth.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        full_name  = request.form.get("full_name", "").strip()
        email      = request.form.get("email", "").strip()
        phone      = request.form.get("phone", "").strip()
        cnic       = request.form.get("cnic", "").strip()
        address    = request.form.get("address", "").strip()
        password   = request.form.get("password", "")
        confirm_pw = request.form.get("confirm_password", "")

        if not all([full_name, email, phone, password]):
            flash("Please fill all required fields.", "danger")
            return render_template("register.html")

        if password != confirm_pw:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return render_template("register.html")

        existing = execute_query(
            "SELECT user_id FROM users WHERE email=%s", (email,), fetch=True)
        if existing:
            flash("Email already registered. Please login.", "danger")
            return render_template("register.html")

        try:
            conn   = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO customers (full_name, email, phone, cnic, address) VALUES (%s,%s,%s,%s,%s)",
                (full_name, email, phone, cnic or None, address))
            customer_id = cursor.lastrowid
            pw_hash = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (full_name, email, password_hash, role, linked_id) VALUES (%s,%s,%s,'customer',%s)",
                (full_name, email, pw_hash, customer_id))
            conn.commit()
            cursor.close()
            conn.close()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("auth.login"))
        except Error as e:
            flash(f"Registration failed: {e}", "danger")

    return render_template("register.html")

# ─────────────────────────────────────────
# REGISTER DRIVER (Admin only) - Changed URL to avoid conflict
# ─────────────────────────────────────────
@auth.route("/admin/register-driver", methods=["GET", "POST"])
@admin_required
def register_driver():
    locations = execute_query("SELECT * FROM locations", fetch=True)

    if request.method == "POST":
        full_name   = request.form.get("full_name", "").strip()
        email       = request.form.get("email", "").strip()
        phone       = request.form.get("phone", "").strip()
        cnic        = request.form.get("cnic", "").strip()
        license_no  = request.form.get("license_no", "").strip()
        location_id = request.form.get("location_id")
        password    = request.form.get("password", "")

        existing = execute_query(
            "SELECT user_id FROM users WHERE email=%s", (email,), fetch=True)
        if existing:
            flash("Email already registered.", "danger")
            return render_template("register_driver.html", locations=locations)

        try:
            conn   = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO drivers (full_name, email, phone, cnic, license_no, current_location_id) VALUES (%s,%s,%s,%s,%s,%s)",
                (full_name, email, phone, cnic, license_no, location_id))
            driver_id = cursor.lastrowid
            pw_hash   = generate_password_hash(password)
            cursor.execute(
                "INSERT INTO users (full_name, email, password_hash, role, linked_id) VALUES (%s,%s,%s,'driver',%s)",
                (full_name, email, pw_hash, driver_id))
            conn.commit()
            cursor.close()
            conn.close()
            flash(f"Driver {full_name} registered!", "success")
            return redirect(url_for("drivers"))
        except Error as e:
            flash(f"Error: {e}", "danger")

    return render_template("register_driver.html", locations=locations)

# ─────────────────────────────────────────
# CUSTOMER PORTAL 
# ─────────────────────────────────────────
@auth.route("/portal/customer")
@login_required
def customer_portal():
    if session.get("role") != "customer":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    customer_id = session.get("linked_id")

    customer = execute_query(
        "SELECT * FROM customers WHERE customer_id=%s",
        (customer_id,), fetch=True)
    customer = customer[0] if customer else {}

    # All bookings with review status
    my_bookings = execute_query("""
        SELECT b.*,
               vt.type_name,
               lp.area AS pickup,
               ld.area AS dropoff,
               d.full_name  AS driver_name,
               d.phone      AS driver_phone,
               d.rating     AS driver_rating,
               p.status     AS payment_status,
               p.method,
               rv.review_id AS already_reviewed,
               rv.rating    AS my_rating
        FROM bookings b
        JOIN vehicle_types vt ON vt.type_id    = b.type_id
        JOIN routes r         ON r.route_id    = b.route_id
        JOIN locations lp     ON lp.location_id = r.pickup_location_id
        JOIN locations ld     ON ld.location_id = r.dropoff_location_id
        LEFT JOIN drivers d   ON d.driver_id   = b.driver_id
        LEFT JOIN payments p  ON p.booking_id  = b.booking_id
        LEFT JOIN reviews rv  ON rv.booking_id = b.booking_id
                              AND rv.customer_id = %s
        WHERE b.customer_id = %s
        ORDER BY b.booking_time DESC
    """, (customer_id, customer_id), fetch=True)

    # Scheduled rides pending driver response
    pending_scheduled = execute_query("""
        SELECT b.*, vt.type_name, lp.area AS pickup, ld.area AS dropoff
        FROM bookings b
        JOIN vehicle_types vt ON vt.type_id    = b.type_id
        JOIN routes r         ON r.route_id    = b.route_id
        JOIN locations lp     ON lp.location_id = r.pickup_location_id
        JOIN locations ld     ON ld.location_id = r.dropoff_location_id
        WHERE b.customer_id = %s
          AND b.booking_type = 'scheduled'
          AND b.driver_response = 'pending'
          AND b.status NOT IN ('cancelled','completed')
        ORDER BY b.scheduled_pickup ASC
    """, (customer_id,), fetch=True)

    stats = execute_query("""
        SELECT
            COUNT(*) AS total_rides,
            SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) AS completed,
            SUM(CASE WHEN status='cancelled' THEN 1 ELSE 0 END) AS cancelled,
            SUM(CASE WHEN booking_type='scheduled' THEN 1 ELSE 0 END) AS scheduled,
            COALESCE(SUM(CASE WHEN status='completed' THEN fare ELSE 0 END), 0) AS total_spent
        FROM bookings WHERE customer_id = %s
    """, (customer_id,), fetch=True)[0]

    # Get wallet balance for customer portal
    wallet_result = execute_query("SELECT wallet_balance FROM customers WHERE customer_id=%s", (customer_id,), fetch=True)
    wallet_balance = wallet_result[0]['wallet_balance'] if wallet_result else 0

    return render_template("customer_portal.html",
                           customer=customer,
                           my_bookings=my_bookings,
                           pending_scheduled=pending_scheduled,
                           stats=stats,
                           wallet_balance=wallet_balance)

# ─────────────────────────────────────────
# DRIVER PORTAL 
# ─────────────────────────────────────────
@auth.route("/portal/driver")
@login_required
def driver_portal():
    if session.get("role") != "driver":
        flash("Access denied.", "danger")
        return redirect(url_for("auth.login"))

    driver_id = session.get("linked_id")

    driver = execute_query(
        "SELECT d.*, l.area AS location FROM drivers d LEFT JOIN locations l ON l.location_id=d.current_location_id WHERE d.driver_id=%s",
        (driver_id,), fetch=True)
    driver = driver[0] if driver else {}

    # Pending scheduled rides driver can accept/reject
    pending_rides = execute_query("""
        SELECT b.*, c.full_name AS customer_name, c.phone AS customer_phone,
               vt.type_name, lp.area AS pickup, ld.area AS dropoff,
               r.distance_km, b.fare
        FROM bookings b
        JOIN customers c      ON c.customer_id  = b.customer_id
        JOIN vehicle_types vt ON vt.type_id     = b.type_id
        JOIN routes r         ON r.route_id     = b.route_id
        JOIN locations lp     ON lp.location_id = r.pickup_location_id
        JOIN locations ld     ON ld.location_id = r.dropoff_location_id
        WHERE b.booking_type = 'scheduled'
          AND b.driver_response = 'pending'
          AND b.status NOT IN ('cancelled','completed')
          AND b.type_id IN (
              SELECT v.type_id FROM vehicles v WHERE v.driver_id = %s AND v.status='active'
          )
        ORDER BY b.scheduled_pickup ASC
    """, (driver_id,), fetch=True)

    # PENDING NEGOTIATIONS - Customer offers waiting for driver response
    pending_negotiations = execute_query("""
        SELECT fn.*, b.fare as original_fare, 
               c.full_name as customer_name, c.phone as customer_phone,
               lp.area AS pickup, ld.area AS dropoff,
               vt.type_name
        FROM fare_negotiations fn
        JOIN bookings b ON b.booking_id = fn.booking_id
        JOIN customers c ON c.customer_id = b.customer_id
        JOIN vehicle_types vt ON vt.type_id = b.type_id
        JOIN routes r ON r.route_id = b.route_id
        JOIN locations lp ON lp.location_id = r.pickup_location_id
        JOIN locations ld ON ld.location_id = r.dropoff_location_id
        WHERE fn.driver_id = %s 
          AND fn.offered_by = 'customer'
          AND fn.status = 'pending'
        ORDER BY fn.created_at DESC
    """, (driver_id,), fetch=True)

    # My assigned trips
    my_trips = execute_query("""
        SELECT b.*, vt.type_name,
               lp.area AS pickup, ld.area AS dropoff,
               c.full_name AS customer_name, c.phone AS customer_phone,
               p.status AS payment_status, p.method, p.amount,
               rv.rating AS customer_rating, rv.comment AS customer_comment
        FROM bookings b
        JOIN vehicle_types vt ON vt.type_id    = b.type_id
        JOIN routes r         ON r.route_id    = b.route_id
        JOIN locations lp     ON lp.location_id = r.pickup_location_id
        JOIN locations ld     ON ld.location_id = r.dropoff_location_id
        JOIN customers c      ON c.customer_id  = b.customer_id
        LEFT JOIN payments p  ON p.booking_id   = b.booking_id
        LEFT JOIN reviews rv  ON rv.booking_id  = b.booking_id
        WHERE b.driver_id = %s
        ORDER BY b.booking_time DESC
    """, (driver_id,), fetch=True)

    # My vehicle
    my_vehicle = execute_query(
        "SELECT v.*, vt.type_name FROM vehicles v JOIN vehicle_types vt ON vt.type_id=v.type_id WHERE v.driver_id=%s AND v.status='active' LIMIT 1",
        (driver_id,), fetch=True)
    my_vehicle = my_vehicle[0] if my_vehicle else None

    # Stats
    stats = execute_query("""
        SELECT
            COUNT(*) AS total_trips,
            COALESCE(SUM(fare), 0) AS total_earned,
            COALESCE(AVG(fare), 0) AS avg_fare,
            SUM(CASE WHEN booking_type='scheduled' THEN 1 ELSE 0 END) AS scheduled_trips
        FROM bookings WHERE driver_id=%s AND status='completed'
    """, (driver_id,), fetch=True)[0]

    # My reviews
    my_reviews = execute_query("""
        SELECT rv.*, c.full_name AS customer_name, b.booking_time
        FROM reviews rv
        JOIN customers c ON c.customer_id = rv.customer_id
        JOIN bookings b  ON b.booking_id  = rv.booking_id
        WHERE rv.driver_id = %s
        ORDER BY rv.created_at DESC LIMIT 10
    """, (driver_id,), fetch=True)

    return render_template("driver_portal.html",
                           driver=driver,
                           pending_rides=pending_rides,
                           pending_negotiations=pending_negotiations,
                           my_trips=my_trips,
                           my_vehicle=my_vehicle,
                           stats=stats,
                           my_reviews=my_reviews)

# ─────────────────────────────────────────
# CHANGE PASSWORD
# ─────────────────────────────────────────
@auth.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        current_pw = request.form.get("current_password", "")
        new_pw     = request.form.get("new_password", "")
        confirm_pw = request.form.get("confirm_password", "")

        if new_pw != confirm_pw:
            flash("New passwords do not match.", "danger")
            return render_template("change_password.html")

        if len(new_pw) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return render_template("change_password.html")

        user = execute_query(
            "SELECT * FROM users WHERE user_id=%s", (session["user_id"],), fetch=True)[0]

        if not check_password_hash(user["password_hash"], current_pw):
            flash("Current password is incorrect.", "danger")
            return render_template("change_password.html")

        execute_query(
            "UPDATE users SET password_hash=%s WHERE user_id=%s",
            (generate_password_hash(new_pw), session["user_id"]))
        flash("Password changed successfully!", "success")

        if session.get("role") == "customer":
            return redirect(url_for("auth.customer_portal"))
        elif session.get("role") == "driver":
            return redirect(url_for("auth.driver_portal"))
        return redirect(url_for("dashboard"))

    return render_template("change_password.html")