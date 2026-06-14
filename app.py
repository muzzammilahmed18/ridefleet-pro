# app.py — Main Flask Application 
# Ride Booking & Fleet Management System
# Features: Scheduled Booking, Driver Accept/Reject, Reviews, Vehicle Search

def last_insert_id():
    result = execute_query("SELECT LAST_INSERT_ID() as id", fetch=True)
    return result[0]['id'] if result else 0

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from db import execute_query, get_connection
from mysql.connector import Error
from auth import auth, login_required, admin_required
from datetime import timedelta, datetime

def auto_assign_driver(booking_id, vehicle_type_id):
    """Automatically assign nearest available driver to a booking"""
    
    # Find nearest available driver with matching vehicle type
    driver = execute_query("""
        SELECT 
            d.driver_id, 
            v.vehicle_id,
            d.status
        FROM drivers d
        JOIN vehicles v ON v.driver_id = d.driver_id
        WHERE d.status = 'available' 
          AND d.verified = 'approved'
          AND v.status = 'active'
          AND v.type_id = %s
        LIMIT 1
    """, (vehicle_type_id,), fetch=True)
    
    if driver:
        driver_id = driver[0]['driver_id']
        vehicle_id = driver[0]['vehicle_id']
        
        # Assign driver to booking
        execute_query("""
            UPDATE bookings 
            SET driver_id = %s, vehicle_id = %s, status = 'confirmed' 
            WHERE booking_id = %s
        """, (driver_id, vehicle_id, booking_id))
        
        # Update driver status
        execute_query("""
            UPDATE drivers SET status = 'on_trip' 
            WHERE driver_id = %s
        """, (driver_id,))
        
        return driver_id
    return None

app = Flask(__name__)
app.secret_key = "ridefleet_secret_2025"
app.permanent_session_lifetime = timedelta(hours=8)
app.register_blueprint(auth)

# ─────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────
@app.route("/")
@login_required
def dashboard():
    if session.get("role") == "customer":
        return redirect(url_for("auth.customer_portal"))
    if session.get("role") == "driver":
        return redirect(url_for("auth.driver_portal"))

    stats = {}
    stats["total_customers"]    = execute_query("SELECT COUNT(*) AS c FROM customers", fetch=True)[0]["c"]
    stats["total_drivers"]      = execute_query("SELECT COUNT(*) AS c FROM drivers",   fetch=True)[0]["c"]
    stats["total_vehicles"]     = execute_query("SELECT COUNT(*) AS c FROM vehicles",  fetch=True)[0]["c"]
    stats["total_bookings"]     = execute_query("SELECT COUNT(*) AS c FROM bookings",  fetch=True)[0]["c"]
    stats["active_bookings"]    = execute_query(
        "SELECT COUNT(*) AS c FROM bookings WHERE status IN ('pending','confirmed','in_progress')", fetch=True)[0]["c"]
    stats["total_revenue"]      = execute_query(
        "SELECT COALESCE(SUM(amount),0) AS r FROM payments WHERE status='completed'", fetch=True)[0]["r"]
    stats["available_drivers"]  = execute_query(
        "SELECT COUNT(*) AS c FROM drivers WHERE status='available'", fetch=True)[0]["c"]
    stats["scheduled_pending"]  = execute_query(
        "SELECT COUNT(*) AS c FROM bookings WHERE booking_type='scheduled' AND driver_response='pending'", fetch=True)[0]["c"]
    stats["total_reviews"]      = execute_query("SELECT COUNT(*) AS c FROM reviews", fetch=True)[0]["c"]

    recent_bookings = execute_query("""
        SELECT b.booking_id, c.full_name AS customer, vt.type_name,
               b.fare, b.status, b.booking_time, b.booking_type
        FROM bookings b
        JOIN customers c      ON c.customer_id = b.customer_id
        JOIN vehicle_types vt ON vt.type_id    = b.type_id
        ORDER BY b.booking_time DESC LIMIT 8
    """, fetch=True)

    revenue_by_type = execute_query("""
        SELECT vt.type_name, COALESCE(SUM(b.fare),0) AS revenue
        FROM vehicle_types vt
        LEFT JOIN bookings b ON b.type_id = vt.type_id AND b.status='completed'
        GROUP BY vt.type_id, vt.type_name
    """, fetch=True)

    top_drivers = execute_query("""
        SELECT d.full_name, d.rating, COUNT(b.booking_id) AS trips,
               COALESCE(SUM(b.fare),0) AS earned
        FROM drivers d
        LEFT JOIN bookings b ON b.driver_id = d.driver_id AND b.status='completed'
        GROUP BY d.driver_id, d.full_name, d.rating
        ORDER BY earned DESC LIMIT 5
    """, fetch=True)

    return render_template("dashboard.html",
                           stats=stats,
                           recent_bookings=recent_bookings,
                           revenue_by_type=revenue_by_type,
                           top_drivers=top_drivers)

# ─────────────────────────────────────────
# CUSTOMERS
# ─────────────────────────────────────────
@app.route("/customers")
@admin_required
def customers():
    search = request.args.get("search", "")
    if search:
        rows = execute_query(
            "SELECT * FROM customers WHERE full_name LIKE %s OR phone LIKE %s OR email LIKE %s ORDER BY customer_id DESC",
            (f"%{search}%", f"%{search}%", f"%{search}%"), fetch=True)
    else:
        rows = execute_query("SELECT * FROM customers ORDER BY customer_id DESC", fetch=True)
    return render_template("customers.html", customers=rows, search=search)

@app.route("/customers/add", methods=["GET", "POST"])
@admin_required
def add_customer():
    if request.method == "POST":
        try:
            execute_query(
                "INSERT INTO customers (full_name, email, phone, cnic, address) VALUES (%s,%s,%s,%s,%s)",
                (request.form["full_name"], request.form["email"],
                 request.form["phone"], request.form["cnic"], request.form["address"]))
            flash("Customer added successfully!", "success")
            return redirect(url_for("customers"))
        except Error as e:
            flash(f"Error: {e}", "danger")
    return render_template("customer_form.html", customer=None, action="Add")

@app.route("/customers/edit/<int:cid>", methods=["GET", "POST"])
@admin_required
def edit_customer(cid):
    customer = execute_query("SELECT * FROM customers WHERE customer_id=%s", (cid,), fetch=True)
    if not customer:
        flash("Customer not found.", "danger")
        return redirect(url_for("customers"))
    customer = customer[0]
    if request.method == "POST":
        try:
            execute_query(
                "UPDATE customers SET full_name=%s, email=%s, phone=%s, cnic=%s, address=%s WHERE customer_id=%s",
                (request.form["full_name"], request.form["email"],
                 request.form["phone"], request.form["cnic"],
                 request.form["address"], cid))
            flash("Customer updated!", "success")
            return redirect(url_for("customers"))
        except Error as e:
            flash(f"Error: {e}", "danger")
    return render_template("customer_form.html", customer=customer, action="Edit")

@app.route("/customers/delete/<int:cid>")
@admin_required
def delete_customer(cid):
    execute_query("UPDATE customers SET is_active=FALSE WHERE customer_id=%s", (cid,))
    flash("Customer deactivated.", "warning")
    return redirect(url_for("customers"))

# ─────────────────────────────────────────
# DRIVERS
# ─────────────────────────────────────────
@app.route("/drivers")
@admin_required
def drivers():
    search = request.args.get("search", "")
    if search:
        rows = execute_query(
            "SELECT d.*, l.area AS location FROM drivers d LEFT JOIN locations l ON l.location_id=d.current_location_id WHERE d.full_name LIKE %s OR d.phone LIKE %s ORDER BY d.driver_id DESC",
            (f"%{search}%", f"%{search}%"), fetch=True)
    else:
        rows = execute_query(
            "SELECT d.*, l.area AS location FROM drivers d LEFT JOIN locations l ON l.location_id=d.current_location_id ORDER BY d.driver_id DESC",
            fetch=True)
    return render_template("drivers.html", drivers=rows, search=search)

@app.route("/drivers/add", methods=["GET", "POST"])
@admin_required
def add_driver():
    locations = execute_query("SELECT * FROM locations", fetch=True)
    if request.method == "POST":
        try:
            execute_query(
                "INSERT INTO drivers (full_name, email, phone, cnic, license_no, current_location_id) VALUES (%s,%s,%s,%s,%s,%s)",
                (request.form["full_name"], request.form["email"], request.form["phone"],
                 request.form["cnic"], request.form["license_no"], request.form["location_id"]))
            flash("Driver added!", "success")
            return redirect(url_for("drivers"))
        except Error as e:
            flash(f"Error: {e}", "danger")
    return render_template("driver_form.html", driver=None, locations=locations, action="Add")

@app.route("/drivers/edit/<int:did>", methods=["GET", "POST"])
@admin_required
def edit_driver(did):
    driver    = execute_query("SELECT * FROM drivers WHERE driver_id=%s", (did,), fetch=True)
    locations = execute_query("SELECT * FROM locations", fetch=True)
    if not driver:
        flash("Driver not found.", "danger")
        return redirect(url_for("drivers"))
    driver = driver[0]
    if request.method == "POST":
        try:
            execute_query(
                "UPDATE drivers SET full_name=%s, email=%s, phone=%s, status=%s, current_location_id=%s WHERE driver_id=%s",
                (request.form["full_name"], request.form["email"], request.form["phone"],
                 request.form["status"], request.form["location_id"], did))
            flash("Driver updated!", "success")
            return redirect(url_for("drivers"))
        except Error as e:
            flash(f"Error: {e}", "danger")
    return render_template("driver_form.html", driver=driver, locations=locations, action="Edit")

# ─────────────────────────────────────────
# VEHICLES
# ─────────────────────────────────────────
@app.route("/vehicles")
@admin_required
def vehicles():
    rows = execute_query("""
        SELECT v.*, d.full_name AS driver_name, vt.type_name
        FROM vehicles v
        JOIN drivers d        ON d.driver_id = v.driver_id
        JOIN vehicle_types vt ON vt.type_id  = v.type_id
        ORDER BY v.vehicle_id DESC
    """, fetch=True)
    return render_template("vehicles.html", vehicles=rows)

@app.route("/vehicles/add", methods=["GET", "POST"])
@admin_required
def add_vehicle():
    drivers_list = execute_query("SELECT driver_id, full_name FROM drivers WHERE is_active=TRUE", fetch=True)
    types_list   = execute_query("SELECT * FROM vehicle_types", fetch=True)
    if request.method == "POST":
        try:
            execute_query(
                "INSERT INTO vehicles (driver_id, type_id, make, model, year, plate_no, color) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                (request.form["driver_id"], request.form["type_id"], request.form["make"],
                 request.form["model"], request.form["year"], request.form["plate_no"], request.form["color"]))
            flash("Vehicle registered!", "success")
            return redirect(url_for("vehicles"))
        except Error as e:
            flash(f"Error: {e}", "danger")
    return render_template("vehicle_form.html", drivers=drivers_list, types=types_list, vehicle=None, action="Add")

@app.route("/vehicles/status/<int:vid>/<string:status>")
@admin_required
def update_vehicle_status(vid, status):
    if status in ("active", "maintenance", "retired"):
        execute_query("UPDATE vehicles SET status=%s WHERE vehicle_id=%s", (status, vid))
        flash(f"Vehicle status updated to {status}.", "info")
    return redirect(url_for("vehicles"))

@app.route("/bookings/new", methods=["GET", "POST"])
@login_required
def new_booking():
    customers_list = execute_query(
        "SELECT customer_id, full_name, phone FROM customers WHERE is_active=TRUE", fetch=True)
    routes_list = execute_query("""
        SELECT r.route_id, lp.area AS pickup, ld.area AS dropoff,
               r.distance_km, r.estimated_time
        FROM routes r
        JOIN locations lp ON lp.location_id = r.pickup_location_id
        JOIN locations ld ON ld.location_id = r.dropoff_location_id
    """, fetch=True)
    types_list = execute_query("SELECT * FROM vehicle_types", fetch=True)
    preselect_customer = session.get("linked_id") if session.get("role") == "customer" else None

    if request.method == "POST":
        booking_type = request.form.get("booking_type", "instant")
        
        # ========== WALLET BALANCE CHECK ==========
        # Only check for customers (not admin booking on behalf)
        if session.get("role") == "customer":
            try:
                # Check if using map mode or route mode
                use_map = request.form.get("use_map") == "1"
                
                if use_map:
                    # Map mode - calculate fare from coordinates
                    plat = float(request.form.get("pickup_lat", 0))
                    plng = float(request.form.get("pickup_lng", 0))
                    dlat = float(request.form.get("dropoff_lat", 0))
                    dlng = float(request.form.get("dropoff_lng", 0))
                    type_id = int(request.form.get("type_id", 0))
                    
                    if plat and dlat:
                        # Calculate distance using haversine formula
                        from math import radians, sin, cos, sqrt, atan2
                        R = 6371
                        lat1, lon1, lat2, lon2 = map(radians, [plat, plng, dlat, dlng])
                        dlat_rad = lat2 - lat1
                        dlon_rad = lon2 - lon1
                        a = sin(dlat_rad/2)**2 + cos(lat1) * cos(lat2) * sin(dlon_rad/2)**2
                        distance_km = R * 2 * atan2(sqrt(a), sqrt(1-a))
                        
                        # Get fare rates
                        vt = execute_query("SELECT base_fare, per_km_rate FROM vehicle_types WHERE type_id=%s", (type_id,), fetch=True)
                        if vt:
                            estimated_fare = float(vt[0]['base_fare']) + (float(vt[0]['per_km_rate']) * distance_km)
                        else:
                            estimated_fare = 0
                    else:
                        estimated_fare = 0
                else:
                    # Route mode - use route_id
                    route_id = int(request.form.get("route_id", 0))
                    type_id = int(request.form.get("type_id", 0))
                    
                    fare_result = execute_query("""
                        SELECT vt.base_fare + (vt.per_km_rate * r.distance_km) AS fare
                        FROM vehicle_types vt, routes r
                        WHERE vt.type_id = %s AND r.route_id = %s
                    """, (type_id, route_id), fetch=True)
                    
                    estimated_fare = fare_result[0]['fare'] if fare_result else 0
                
                if estimated_fare > 0:
                    customer_id = session.get("linked_id")
                    customer = execute_query("SELECT wallet_balance FROM customers WHERE customer_id=%s", (customer_id,), fetch=True)
                    wallet_balance = customer[0]['wallet_balance'] if customer else 0
                    
                    if wallet_balance < estimated_fare:
                        flash(f"⚠️ Warning: Your wallet balance is PKR {wallet_balance:,.0f}. Ride fare is PKR {estimated_fare:,.0f}. Please add money to wallet or pay with cash/card at ride end.", "warning")
                    else:
                        flash(f"✅ PKR {estimated_fare:,.0f} will be deducted from your wallet when ride completes.", "info")
            except Exception as e:
                print(f"Wallet check error: {e}")
                pass  # Skip wallet check if error
        # ========== END OF WALLET CHECK ==========
        
        try:
            conn = get_connection()
            cursor = conn.cursor()

            if booking_type == "scheduled":
                # Scheduled ride via stored procedure
                sched_pickup = request.form.get("scheduled_pickup")
                sched_dropoff = request.form.get("scheduled_dropoff")

                if not sched_pickup or not sched_dropoff:
                    flash("Please select pickup and dropoff times for scheduled ride.", "danger")
                    return render_template("booking_form.html",
                                           customers=customers_list, routes=routes_list,
                                           types=types_list, preselect_customer=preselect_customer)

                # Validate times
                dt_pickup = datetime.strptime(sched_pickup, "%Y-%m-%dT%H:%M")
                dt_dropoff = datetime.strptime(sched_dropoff, "%Y-%m-%dT%H:%M")
                if dt_pickup <= datetime.now():
                    flash("Scheduled pickup must be in the future.", "danger")
                    return render_template("booking_form.html",
                                           customers=customers_list, routes=routes_list,
                                           types=types_list, preselect_customer=preselect_customer)
                if dt_dropoff <= dt_pickup:
                    flash("Dropoff time must be after pickup time.", "danger")
                    return render_template("booking_form.html",
                                           customers=customers_list, routes=routes_list,
                                           types=types_list, preselect_customer=preselect_customer)

                args = (int(request.form["customer_id"]),
                        int(request.form["route_id"]),
                        int(request.form["type_id"]),
                        sched_pickup, sched_dropoff, 0, 0.0)
                cursor.callproc("ScheduleRide", args)
                conn.commit()
                cursor.execute("SELECT @_ScheduleRide_5, @_ScheduleRide_6")
                out = cursor.fetchone()
                booking_id = out[0]
                fare = out[1]

                if fare is not None:
                    flash(f"Ride scheduled! Booking #{booking_id} | Fare: PKR {fare:.2f} | Awaiting driver.", "success")
                else:
                    flash(f"Ride scheduled! Booking #{booking_id} | Awaiting driver.", "success")

            else:
                # Instant ride via BookRide procedure
                args = (int(request.form["customer_id"]),
                        int(request.form["route_id"]),
                        int(request.form["type_id"]),
                        0, 0.0)
                cursor.callproc("BookRide", args)
                conn.commit()
                cursor.execute("SELECT @_BookRide_3, @_BookRide_4")
                out = cursor.fetchone()
                booking_id = out[0]
                fare = out[1]
                
                # ========== AUTO-ASSIGN DRIVER ==========
                assigned_driver = None
                if booking_id:
                    vehicle_type_id = int(request.form["type_id"])
                    
                    # Find available driver
                    driver_result = execute_query("""
                        SELECT d.driver_id, v.vehicle_id
                        FROM drivers d
                        JOIN vehicles v ON v.driver_id = d.driver_id
                        WHERE d.status = 'available' 
                          AND d.verified = 'approved'
                          AND v.status = 'active'
                          AND v.type_id = %s
                        LIMIT 1
                    """, (vehicle_type_id,), fetch=True)
                    
                    if driver_result:
                        driver_id = driver_result[0]['driver_id']
                        vehicle_id = driver_result[0]['vehicle_id']
                        
                        # Assign driver
                        execute_query("""
                            UPDATE bookings 
                            SET driver_id = %s, vehicle_id = %s, status = 'confirmed' 
                            WHERE booking_id = %s
                        """, (driver_id, vehicle_id, booking_id))
                        
                        # Update driver status
                        execute_query("""
                            UPDATE drivers SET status = 'on_trip' 
                            WHERE driver_id = %s
                        """, (driver_id,))
                        
                        assigned_driver = driver_id
                # ========== END AUTO-ASSIGN ==========
                
                if fare is not None:
                    if assigned_driver:
                        flash(f"Booking #{booking_id} created! Driver assigned. Fare: PKR {fare:.2f}", "success")
                    else:
                        flash(f"Booking #{booking_id} created! Fare: PKR {fare:.2f} | No driver available", "warning")
                else:
                    flash(f"Booking #{booking_id} created successfully!", "success")

            cursor.close()
            conn.close()
            if session.get("role") == "customer":
                return redirect(url_for("auth.customer_portal"))
            return redirect(url_for("dashboard"))

        except Error as e:
            flash(f"Error: {e}", "danger")

    return render_template("booking_form.html",
                           customers=customers_list, routes=routes_list,
                           types=types_list, preselect_customer=preselect_customer)
# ─────────────────────────────────────────
# BOOKINGS MANAGEMENT (List, Assign, Complete, Cancel, Start)
# ─────────────────────────────────────────
@app.route("/bookings")
@admin_required
def bookings():
    status_filter = request.args.get("status", "")
    btype_filter  = request.args.get("btype", "")
    sql = """
        SELECT b.*, c.full_name AS customer_name, d.full_name AS driver_name,
               vt.type_name, lp.area AS pickup, ld.area AS dropoff
        FROM bookings b
        JOIN customers c      ON c.customer_id  = b.customer_id
        LEFT JOIN drivers d   ON d.driver_id    = b.driver_id
        JOIN vehicle_types vt ON vt.type_id     = b.type_id
        JOIN routes r         ON r.route_id     = b.route_id
        JOIN locations lp     ON lp.location_id = r.pickup_location_id
        JOIN locations ld     ON ld.location_id = r.dropoff_location_id
        WHERE 1=1
    """
    params = []
    if status_filter:
        sql += " AND b.status = %s"
        params.append(status_filter)
    if btype_filter:
        sql += " AND b.booking_type = %s"
        params.append(btype_filter)
    sql += " ORDER BY b.booking_id DESC"
    rows = execute_query(sql, tuple(params) if params else None, fetch=True)
    return render_template("bookings.html", bookings=rows,
                           status_filter=status_filter, btype_filter=btype_filter)


@app.route("/bookings/assign/<int:bid>", methods=["GET", "POST"])
@admin_required
def assign_driver(bid):
    booking = execute_query("SELECT * FROM bookings WHERE booking_id=%s", (bid,), fetch=True)
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("bookings"))
    booking = booking[0]
    
    drivers_available = execute_query("""
        SELECT d.driver_id, d.full_name, v.vehicle_id, v.plate_no, vt.type_name
        FROM drivers d
        JOIN vehicles v      ON v.driver_id = d.driver_id
        JOIN vehicle_types vt ON vt.type_id  = v.type_id
        WHERE d.status='available' AND v.status='active'
    """, fetch=True)
    
    if request.method == "POST":
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.callproc("AssignDriver",
                            (bid, int(request.form["driver_id"]), int(request.form["vehicle_id"])))
            conn.commit()
            cursor.close()
            conn.close()
            flash(f"Driver assigned to booking #{bid}!", "success")
            return redirect(url_for("bookings"))
        except Error as e:
            flash(f"Error: {e}", "danger")
    
    return render_template("assign_driver.html", booking=booking, drivers=drivers_available)


@app.route("/bookings/complete/<int:bid>", methods=["POST"])
@admin_required
def complete_booking(bid):
    method = request.form.get("method", "cash")
    
    # Get booking details
    booking = execute_query("SELECT * FROM bookings WHERE booking_id=%s", (bid,), fetch=True)[0]
    customer_id = booking['customer_id']
    fare = booking['fare']
    
        # Check if paying with wallet
    if method == "wallet":
        # Get customer's wallet balance from customers table
        customer_balance = execute_query("SELECT wallet_balance FROM customers WHERE customer_id=%s", (customer_id,), fetch=True)
        balance = customer_balance[0]['wallet_balance'] if customer_balance else 0
        
        if balance >= fare:
            # Call stored procedure to pay with wallet
            execute_query("CALL PayWithWallet(%s, %s)", (bid, customer_id))
            flash(f"Payment of PKR {fare} deducted from wallet!", "success")
            method = "wallet_paid"
        else:
            flash("Insufficient wallet balance! Please use other payment method.", "danger")
            return redirect(url_for("bookings"))
    
    # Process ride completion
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.callproc("CompleteRide", (bid, method))
        conn.commit()
        cursor.close()
        conn.close()
        flash("Ride completed successfully!", "success")
    except Error as e:
        flash(f"Error: {e}", "danger")
    
    return redirect(url_for("bookings"))


@app.route("/bookings/cancel/<int:bid>", methods=["POST"])
@login_required
def cancel_booking(bid):
    reason = request.form.get("reason", "Cancelled by admin")
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.callproc("CancelBooking", (bid, reason))
        conn.commit()
        cursor.close()
        conn.close()
        flash(f"Booking #{bid} cancelled.", "warning")
    except Error as e:
        flash(f"Error: {e}", "danger")
    
    if session.get("role") == "customer":
        return redirect(url_for("auth.customer_portal"))
    return redirect(url_for("bookings"))


@app.route("/bookings/start/<int:bid>")
@login_required
def start_ride(bid):
    # Security check for drivers - can only start their own assigned rides
    if session.get("role") == "driver":
        driver_id = session.get("linked_id")
        booking = execute_query(
            "SELECT driver_id FROM bookings WHERE booking_id=%s", 
            (bid,), fetch=True)
        if not booking:
            flash("Booking not found!", "danger")
            return redirect(url_for("auth.driver_portal"))
        if booking[0]['driver_id'] != driver_id:
            flash("You can only start rides assigned to you!", "danger")
            return redirect(url_for("auth.driver_portal"))
    
    try:
        execute_query(
            "UPDATE bookings SET status='in_progress' WHERE booking_id=%s AND status='confirmed'",
            (bid,))
        flash(f"Ride #{bid} started!", "info")
    except Error as e:
        flash(f"Error: {e}", "danger")
    
    if session.get("role") == "driver":
        return redirect(url_for("auth.driver_portal"))
    return redirect(url_for("bookings"))

# SCHEDULED RIDES — Driver Accept/Reject
# ─────────────────────────────────────────
@app.route("/scheduled")
@admin_required
def scheduled_rides():
    rides = execute_query("SELECT * FROM PendingScheduledRidesView ORDER BY scheduled_pickup ASC", fetch=True)
    all_scheduled = execute_query("""
        SELECT b.*, c.full_name AS customer_name, d.full_name AS driver_name,
               vt.type_name, lp.area AS pickup, ld.area AS dropoff
        FROM bookings b
        JOIN customers c      ON c.customer_id  = b.customer_id
        LEFT JOIN drivers d   ON d.driver_id    = b.driver_id
        JOIN vehicle_types vt ON vt.type_id     = b.type_id
        JOIN routes r         ON r.route_id     = b.route_id
        JOIN locations lp     ON lp.location_id = r.pickup_location_id
        JOIN locations ld     ON ld.location_id = r.dropoff_location_id
        WHERE b.booking_type = 'scheduled'
        ORDER BY b.scheduled_pickup DESC
    """, fetch=True)
    drivers_available = execute_query(
        """SELECT d.driver_id, d.full_name, v.vehicle_id, v.plate_no
           FROM drivers d JOIN vehicles v ON v.driver_id=d.driver_id
           WHERE d.status='available' AND v.status='active'""", fetch=True)
    return render_template("scheduled_rides.html",
                           pending_rides=rides,
                           all_scheduled=all_scheduled,
                           drivers=drivers_available)


@app.route("/scheduled/respond/<int:bid>", methods=["POST"])
@login_required
def respond_to_ride(bid):
    response   = request.form.get("response")
    driver_id  = request.form.get("driver_id")
    vehicle_id = request.form.get("vehicle_id")

    # Driver responding themselves
    if session.get("role") == "driver" and not driver_id:
        driver_id  = session.get("linked_id")
        vehicle_id = execute_query(
            "SELECT vehicle_id FROM vehicles WHERE driver_id=%s AND status='active' LIMIT 1",
            (driver_id,), fetch=True)
        vehicle_id = vehicle_id[0]["vehicle_id"] if vehicle_id else None

    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.callproc("RespondToRide", (bid, int(driver_id), int(vehicle_id or 0), response))
        conn.commit()
        cursor.close()
        conn.close()
        flash(f"Ride {response} successfully!", "success" if response == "accepted" else "warning")
    except Error as e:
        flash(f"Error: {e}", "danger")

    if session.get("role") == "driver":
        return redirect(url_for("auth.driver_portal"))
    return redirect(url_for("scheduled_rides"))

# ─────────────────────────────────────────
# REVIEWS & RATINGS
# ─────────────────────────────────────────
@app.route("/reviews")
@admin_required
def reviews():
    all_reviews = execute_query("""
        SELECT rv.*, c.full_name AS customer_name,
               d.full_name AS driver_name, b.booking_time
        FROM reviews rv
        JOIN customers c ON c.customer_id = rv.customer_id
        JOIN drivers d   ON d.driver_id   = rv.driver_id
        JOIN bookings b  ON b.booking_id  = rv.booking_id
        ORDER BY rv.created_at DESC
    """, fetch=True)
    driver_ratings = execute_query("SELECT * FROM DriverRatingsView ORDER BY avg_rating DESC", fetch=True)
    return render_template("reviews.html",
                           all_reviews=all_reviews,
                           driver_ratings=driver_ratings)

@app.route("/reviews/submit/<int:bid>", methods=["GET", "POST"])
@login_required
def submit_review(bid):
    booking = execute_query("""
        SELECT b.*, d.full_name AS driver_name, d.driver_id,
               lp.area AS pickup, ld.area AS dropoff
        FROM bookings b
        LEFT JOIN drivers d ON d.driver_id = b.driver_id
        JOIN routes r       ON r.route_id  = b.route_id
        JOIN locations lp   ON lp.location_id = r.pickup_location_id
        JOIN locations ld   ON ld.location_id = r.dropoff_location_id
        WHERE b.booking_id = %s
    """, (bid,), fetch=True)

    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("auth.customer_portal"))

    booking = booking[0]

    # Check already reviewed
    existing = execute_query(
        "SELECT review_id FROM reviews WHERE booking_id=%s", (bid,), fetch=True)
    if existing:
        flash("You have already reviewed this ride.", "warning")
        return redirect(url_for("auth.customer_portal"))

    if request.method == "POST":
        rating  = int(request.form.get("rating", 5))
        comment = request.form.get("comment", "")
        try:
            conn   = get_connection()
            cursor = conn.cursor()
            cursor.callproc("SubmitReview",
                            (bid, booking["customer_id"],
                             booking["driver_id"], rating, comment))
            conn.commit()
            cursor.close()
            conn.close()
            flash("Review submitted! Thank you.", "success")
        except Error as e:
            flash(f"Error: {e}", "danger")
        return redirect(url_for("auth.customer_portal"))

    return render_template("submit_review.html", booking=booking)

# ─────────────────────────────────────────
# VEHICLE SEARCH
# ─────────────────────────────────────────
@app.route("/search", methods=["GET", "POST"])
@login_required
def search_vehicles():
    vehicle_types = execute_query("SELECT * FROM vehicle_types", fetch=True)
    locations     = execute_query("SELECT * FROM locations ORDER BY city, area", fetch=True)
    results       = []
    searched      = False
    filters       = {}

    if request.method == "POST":
        searched    = True
        type_filter = request.form.get("type_id", "")
        loc_filter  = request.form.get("location_id", "")
        filters     = {"type_id": type_filter, "location_id": loc_filter}

        sql    = "SELECT * FROM AvailableVehiclesView WHERE 1=1"
        params = []

        if type_filter:
            sql += " AND type_name = (SELECT type_name FROM vehicle_types WHERE type_id = %s)"
            params.append(type_filter)
        if loc_filter:
            sql += " AND driver_location = (SELECT area FROM locations WHERE location_id = %s)"
            params.append(loc_filter)

        results = execute_query(sql, tuple(params) if params else None, fetch=True)

        # Log search
        execute_query(
            "INSERT INTO search_logs (customer_id, vehicle_type, location_id, results_found) VALUES (%s,%s,%s,%s)",
            (session.get("linked_id"),
             type_filter or None,
             loc_filter or None,
             len(results)))

    return render_template("search_vehicles.html",
                           vehicle_types=vehicle_types,
                           locations=locations,
                           results=results,
                           searched=searched,
                           filters=filters)

# ─────────────────────────────────────────
# PAYMENTS
# ─────────────────────────────────────────
@app.route("/payments")
@admin_required
def payments():
    rows = execute_query("""
        SELECT p.*, c.full_name AS customer_name, b.fare
        FROM payments p
        JOIN bookings b  ON b.booking_id  = p.booking_id
        JOIN customers c ON c.customer_id = b.customer_id
        ORDER BY p.payment_id DESC
    """, fetch=True)
    return render_template("payments.html", payments=rows)

# Add money to wallet (NEW VERSION)
@app.route("/wallet/add", methods=["POST"])
@login_required
def add_money_to_wallet():
    if session.get("role") != "customer":
        flash("Only customers can use wallet!", "danger")
        return redirect(url_for("auth.customer_portal"))
    
    amount = float(request.form.get("amount", 0))
    customer_id = session.get("linked_id")
    
    if amount < 100:
        flash("Minimum add amount is PKR 100!", "danger")
        return redirect(url_for("auth.customer_portal"))
    
    # Call stored procedure to add money
    execute_query("CALL TopUpWallet(%s, %s, 'Online top-up')", (customer_id, amount))
    
    flash(f"PKR {amount:,.0f} added to your wallet!", "success")
    return redirect(url_for("wallet"))

# Get wallet balance (NEW VERSION)
@app.route("/api/wallet/balance")
@login_required
def wallet_balance():
    customer_id = session.get("linked_id")
    result = execute_query("SELECT wallet_balance FROM customers WHERE customer_id=%s", (customer_id,), fetch=True)
    balance = result[0]['wallet_balance'] if result else 0
    return jsonify({"balance": balance})

@app.route("/wallet")
@login_required
def wallet():
    if session.get("role") == "admin":
        # Admin view - get all customers with wallet balance
        wallets = execute_query("""
            SELECT 
                c.customer_id,
                c.full_name, 
                c.phone,
                c.email,
                c.wallet_balance,
                COUNT(wt.txn_id) as total_transactions,
                COALESCE(SUM(CASE WHEN wt.type = 'topup' THEN wt.amount ELSE 0 END), 0) as total_topup,
                COALESCE(SUM(CASE WHEN wt.type = 'deduct' THEN wt.amount ELSE 0 END), 0) as total_spent
            FROM customers c
            LEFT JOIN wallet_transactions wt ON wt.customer_id = c.customer_id
            GROUP BY c.customer_id, c.full_name, c.phone, c.email, c.wallet_balance
            ORDER BY c.wallet_balance DESC
        """, fetch=True)
        return render_template("wallet_admin.html", wallets=wallets)
    
    # Customer view
    customer_id = session.get("linked_id")
    customer = execute_query("SELECT * FROM customers WHERE customer_id=%s", (customer_id,), fetch=True)
    customer = customer[0] if customer else {}
    
    transactions = execute_query("""
        SELECT * FROM wallet_transactions 
        WHERE customer_id=%s 
        ORDER BY created_at DESC LIMIT 20
    """, (customer_id,), fetch=True)
    
    return render_template("wallet.html", 
                          customer=customer, 
                          transactions=transactions,
                          wallet_balance=customer.get('wallet_balance', 0))

# Customer payment page (NEW)
@app.route("/pay/<int:bid>", methods=["GET", "POST"])
@login_required
def customer_pay(bid):
    if session.get("role") != "customer":
        flash("Only customers can make payments!", "danger")
        return redirect(url_for("auth.customer_portal"))
    
    customer_id = session.get("linked_id")
    
    booking = execute_query("""
        SELECT b.*, vt.type_name,
               lp.area AS pickup, 
               ld.area AS dropoff,
               d.full_name AS driver_name
        FROM bookings b
        JOIN vehicle_types vt ON vt.type_id = b.type_id
        JOIN routes r ON r.route_id = b.route_id
        JOIN locations lp ON lp.location_id = r.pickup_location_id
        JOIN locations ld ON ld.location_id = r.dropoff_location_id
        LEFT JOIN drivers d ON d.driver_id = b.driver_id
        WHERE b.booking_id = %s AND b.customer_id = %s
    """, (bid, customer_id), fetch=True)
    
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("auth.customer_portal"))
    
    booking = booking[0]
    
    if request.method == "POST":
        method = request.form.get("method")
        try:
            execute_query("CALL CustomerPayRide(%s, %s, %s)", (bid, customer_id, method))
            flash("Payment successful! Ride completed.", "success")
            return redirect(url_for("auth.customer_portal"))
        except Error as e:
            flash(f"Payment failed: {e}", "danger")
    
    wallet_balance = execute_query("SELECT wallet_balance FROM customers WHERE customer_id=%s", (customer_id,), fetch=True)
    balance = wallet_balance[0]['wallet_balance'] if wallet_balance else 0
    
    return render_template("customer_pay.html", booking=booking, wallet_balance=balance)
# ─────────────────────────────────────────
# REPORTS
# ─────────────────────────────────────────
@app.route("/reports")
@admin_required
def reports():
    driver_earnings = execute_query(
        "SELECT * FROM DriverEarningsView ORDER BY total_earnings DESC", fetch=True)
    revenue_by_type = execute_query(
        "SELECT * FROM RevenueByTypeView ORDER BY total_revenue DESC", fetch=True)
    logs            = execute_query(
        "SELECT * FROM system_logs ORDER BY logged_at DESC LIMIT 30", fetch=True)
    active_bookings = execute_query("SELECT * FROM ActiveBookingsView",       fetch=True)
    driver_ratings  = execute_query(
        "SELECT * FROM DriverRatingsView ORDER BY avg_rating DESC",           fetch=True)
    scheduled_stats = execute_query("""
        SELECT
          COUNT(*) AS total_scheduled,
          SUM(CASE WHEN driver_response='accepted' THEN 1 ELSE 0 END) AS accepted,
          SUM(CASE WHEN driver_response='rejected' THEN 1 ELSE 0 END) AS rejected,
          SUM(CASE WHEN driver_response='pending'  THEN 1 ELSE 0 END) AS pending
        FROM bookings WHERE booking_type='scheduled'
    """, fetch=True)[0]
    return render_template("reports.html",
                           driver_earnings=driver_earnings,
                           revenue_by_type=revenue_by_type,
                           logs=logs,
                           active_bookings=active_bookings,
                           driver_ratings=driver_ratings,
                           scheduled_stats=scheduled_stats)

# ─────────────────────────────────────────
# LOCATIONS
# ─────────────────────────────────────────
@app.route("/locations")
@admin_required
def locations():
    rows = execute_query("SELECT * FROM locations ORDER BY city, area", fetch=True)
    return render_template("locations.html", locations=rows)

@app.route("/locations/add", methods=["GET", "POST"])
@admin_required
def add_location():
    if request.method == "POST":
        execute_query(
            "INSERT INTO locations (city, area, latitude, longitude) VALUES (%s,%s,%s,%s)",
            (request.form["city"], request.form["area"],
             request.form.get("latitude") or None,
             request.form.get("longitude") or None))
        flash("Location added!", "success")
        return redirect(url_for("locations"))
    return render_template("location_form.html")

# ─────────────────────────────────────────
# USERS MANAGEMENT
# ─────────────────────────────────────────
@app.route("/users")
@admin_required
def manage_users():
    rows = execute_query("SELECT * FROM users ORDER BY created_at DESC", fetch=True)
    return render_template("users.html", users=rows)

@app.route("/users/toggle/<int:uid>")
@admin_required
def toggle_user(uid):
    execute_query("UPDATE users SET is_active = NOT is_active WHERE user_id=%s", (uid,))
    flash("User status updated.", "info")
    return redirect(url_for("manage_users"))

# ─────────────────────────────────────────
# FARE ESTIMATION API
# ─────────────────────────────────────────
@app.route("/api/estimate_fare")
def estimate_fare():
    route_id = request.args.get("route_id")
    type_id  = request.args.get("type_id")
    if not route_id or not type_id:
        return jsonify({"error": "Missing parameters"}), 400
    result = execute_query("""
        SELECT vt.base_fare + (vt.per_km_rate * r.distance_km) AS fare,
               r.distance_km, r.estimated_time, vt.type_name
        FROM vehicle_types vt, routes r
        WHERE vt.type_id=%s AND r.route_id=%s
    """, (type_id, route_id), fetch=True)
    if result:
        row = result[0]
        return jsonify({"fare": float(row["fare"]),
                        "distance": float(row["distance_km"]),
                        "eta": row["estimated_time"],
                        "type": row["type_name"]})
    return jsonify({"error": "Not found"}), 404

# ============================================================
# DRIVER SELF-REGISTRATION & VERIFICATION
# ============================================================

@app.route("/register/driver", methods=["GET", "POST"])
def register_driver_request():
    """Driver self-registration form"""
    
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        cnic = request.form.get("cnic", "").strip()
        license_no = request.form.get("license_no", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        
        # Validation
        if not all([full_name, email, phone, license_no, password]):
            flash("Please fill all required fields.", "danger")
            return render_template("register_driver_request.html")
        
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register_driver_request.html")
        
        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return render_template("register_driver_request.html")
        
        # Check if email already exists
        existing = execute_query("SELECT user_id FROM users WHERE email=%s", (email,), fetch=True)
        if existing:
            flash("Email already registered. Please login.", "danger")
            return render_template("register_driver_request.html")
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Insert driver with 'pending' verification
            cursor.execute("""
                INSERT INTO drivers (full_name, email, phone, cnic, license_no, verified, status)
                VALUES (%s, %s, %s, %s, %s, 'pending', 'offline')
            """, (full_name, email, phone, cnic, license_no))
            
            driver_id = cursor.lastrowid
            
            # Create user account (disabled until admin approves)
            from werkzeug.security import generate_password_hash
            pw_hash = generate_password_hash(password)
            
            cursor.execute("""
                INSERT INTO users (full_name, email, password_hash, role, linked_id, is_active)
                VALUES (%s, %s, %s, 'driver', %s, FALSE)
            """, (full_name, email, pw_hash, driver_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash("Registration request submitted! Admin will verify you soon.", "success")
            return redirect(url_for("auth.login"))
            
        except Error as e:
            flash(f"Registration failed: {e}", "danger")
    
    # GET request - show registration form
    return render_template("register_driver_request.html")


@app.route("/drivers/pending")
@admin_required
def pending_drivers():
    """Admin view - Show all pending driver verifications"""
    
    pending = execute_query("""
        SELECT d.*, u.email as login_email
        FROM drivers d
        LEFT JOIN users u ON u.linked_id = d.driver_id AND u.role = 'driver'
        WHERE d.verified = 'pending'
        ORDER BY d.submitted_at DESC
    """, fetch=True)
    
    return render_template("pending_drivers.html", drivers=pending)


@app.route("/drivers/verify/<int:did>/<string:action>", methods=["POST"])
@admin_required
def verify_driver(did, action):
    """Admin approves or rejects a driver"""
    
    note = request.form.get("note", "")
    
    if action == "approve":
        # Approve driver
        execute_query("UPDATE drivers SET verified='approved', status='available' WHERE driver_id=%s", (did,))
        execute_query("UPDATE users SET is_active=TRUE WHERE linked_id=%s AND role='driver'", (did,))
        flash("Driver approved successfully! They can now login.", "success")
        
    elif action == "reject":
        # Reject driver with reason
        execute_query("""
            UPDATE drivers SET verified='rejected', rejection_note=%s, status='offline' 
            WHERE driver_id=%s
        """, (note, did))
        execute_query("UPDATE users SET is_active=FALSE WHERE linked_id=%s AND role='driver'", (did,))
        flash("Driver rejected.", "warning")
    
    else:
        flash("Invalid action.", "danger")
    
    return redirect(url_for("pending_drivers"))


@app.route("/driver/pending")
@login_required
def driver_pending():
    """Page shown to driver when account is pending approval"""
    
    if session.get("role") != "driver":
        return redirect(url_for("dashboard"))
    
    driver_id = session.get("linked_id")
    driver = execute_query("SELECT verified, rejection_note FROM drivers WHERE driver_id=%s", (driver_id,), fetch=True)
    
    if not driver:
        flash("Driver not found.", "danger")
        return redirect(url_for("auth.logout"))
    
    driver = driver[0]
    
    if driver['verified'] == 'approved':
        return redirect(url_for("auth.driver_portal"))
    
    return render_template("driver_pending.html", driver=driver)

# ============================================================
# FARE NEGOTIATION ROUTES
# ============================================================

@app.route("/negotiate/<int:bid>", methods=["GET", "POST"])
@login_required
def negotiate(bid):
    """Fare negotiation page for a specific booking"""
    
    # Get booking details
    booking = execute_query("""
        SELECT b.*, c.full_name AS customer_name, c.phone AS customer_phone,
               d.full_name AS driver_name, d.driver_id AS driver_id,
               vt.type_name, lp.area AS pickup, ld.area AS dropoff
        FROM bookings b
        JOIN customers c ON c.customer_id = b.customer_id
        LEFT JOIN drivers d ON d.driver_id = b.driver_id
        JOIN vehicle_types vt ON vt.type_id = b.type_id
        JOIN routes r ON r.route_id = b.route_id
        JOIN locations lp ON lp.location_id = r.pickup_location_id
        JOIN locations ld ON ld.location_id = r.dropoff_location_id
        WHERE b.booking_id = %s
    """, (bid,), fetch=True)
    
    if not booking:
        flash("Booking not found.", "danger")
        if session.get("role") == "customer":
            return redirect(url_for("auth.customer_portal"))
        return redirect(url_for("dashboard"))
    
    booking = booking[0]
    
    # Check authorization
    if session.get("role") == "customer" and booking['customer_id'] != session.get("linked_id"):
        flash("You can only negotiate your own bookings.", "danger")
        return redirect(url_for("auth.customer_portal"))
    
    # Get negotiation history
    negotiations = execute_query("""
        SELECT fn.*, 
               CASE WHEN fn.offered_by = 'customer' THEN c.full_name ELSE d.full_name END as offered_by_name
        FROM fare_negotiations fn
        LEFT JOIN customers c ON c.customer_id = (SELECT customer_id FROM bookings WHERE booking_id = fn.booking_id)
        LEFT JOIN drivers d ON d.driver_id = fn.driver_id
        WHERE fn.booking_id = %s
        ORDER BY fn.created_at DESC
    """, (bid,), fetch=True)
    
    if request.method == "POST":
        action = request.form.get("action")
        offered_fare = request.form.get("offered_fare")
        note = request.form.get("note", "")
        negotiation_id = request.form.get("negotiation_id")
        
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            if action == "customer_offer":
                offered_by = "customer"
                driver_id = booking.get('driver_id')
                if not driver_id:
                    driver_id = request.form.get("driver_id")
                    if not driver_id:
                        flash("Please select a driver.", "danger")
                        return redirect(url_for("negotiate", bid=bid))
                
                cursor.execute("""
                    INSERT INTO fare_negotiations (booking_id, driver_id, offered_by, offered_fare, note)
                    VALUES (%s, %s, %s, %s, %s)
                """, (bid, driver_id, offered_by, offered_fare, note))
                flash("Offer sent to driver!", "success")
                
            elif action == "driver_offer":
                offered_by = "driver"
                driver_id = session.get("linked_id")
                cursor.execute("""
                    INSERT INTO fare_negotiations (booking_id, driver_id, offered_by, offered_fare, note)
                    VALUES (%s, %s, %s, %s, %s)
                """, (bid, driver_id, offered_by, offered_fare, note))
                flash("Offer sent to customer!", "success")
                
            elif action == "accept_offer" and negotiation_id:
                cursor.execute("UPDATE fare_negotiations SET status='accepted' WHERE negotiation_id=%s", (negotiation_id,))
                new_fare = execute_query("SELECT offered_fare FROM fare_negotiations WHERE negotiation_id=%s", (negotiation_id,), fetch=True)[0]['offered_fare']
                cursor.execute("UPDATE bookings SET fare=%s WHERE booking_id=%s", (new_fare, bid))
                cursor.execute("UPDATE payments SET amount=%s WHERE booking_id=%s", (new_fare, bid))
                flash(f"Offer accepted! New fare: PKR {float(new_fare):,.2f}", "success")
                
            elif action == "reject_offer" and negotiation_id:
                cursor.execute("UPDATE fare_negotiations SET status='rejected' WHERE negotiation_id=%s", (negotiation_id,))
                flash("Offer rejected.", "warning")
                
            elif action == "counter_offer" and negotiation_id:
                cursor.execute("UPDATE fare_negotiations SET status='countered' WHERE negotiation_id=%s", (negotiation_id,))
                offered_by = "customer" if session.get("role") == "customer" else "driver"
                driver_id = booking['driver_id'] if offered_by == "customer" else session.get("linked_id")
                cursor.execute("""
                    INSERT INTO fare_negotiations (booking_id, driver_id, offered_by, offered_fare, note)
                    VALUES (%s, %s, %s, %s, %s)
                """, (bid, driver_id, offered_by, offered_fare, note))
                flash("Counter offer sent!", "info")
            
            conn.commit()
            cursor.close()
            conn.close()
            
        except Error as e:
            flash(f"Error: {e}", "danger")
        
        return redirect(url_for("negotiate", bid=bid))
    
        # Get available drivers for customer to negotiate with
    available_drivers = []
    if session.get("role") == "customer" and not booking.get('driver_id'):
        # Show ALL approved drivers (not just available ones)
        available_drivers = execute_query("""
            SELECT 
                d.driver_id, 
                d.full_name, 
                COALESCE(d.rating, 5.0) as rating,
                COALESCE(vt.type_name, 'No Vehicle') as type_name,
                d.status
            FROM drivers d
            LEFT JOIN vehicles v ON v.driver_id = d.driver_id
            LEFT JOIN vehicle_types vt ON vt.type_id = v.type_id
            WHERE d.verified = 'approved' AND d.is_active = TRUE
            ORDER BY d.full_name
        """, fetch=True)
    
    return render_template("negotiate.html", 
                          booking=booking, 
                          negotiations=negotiations,
                          available_drivers=available_drivers,
                          role=session.get("role"))


@app.route("/my-negotiations")
@login_required
def my_negotiations():
    """View all active negotiations for customer or driver"""
    
    if session.get("role") == "customer":
        customer_id = session.get("linked_id")
        negotiations = execute_query("""
            SELECT fn.*, b.fare as original_fare, d.full_name as driver_name,
                   vt.type_name, lp.area AS pickup, ld.area AS dropoff
            FROM fare_negotiations fn
            JOIN bookings b ON b.booking_id = fn.booking_id
            JOIN drivers d ON d.driver_id = fn.driver_id
            JOIN vehicle_types vt ON vt.type_id = b.type_id
            JOIN routes r ON r.route_id = b.route_id
            JOIN locations lp ON lp.location_id = r.pickup_location_id
            JOIN locations ld ON ld.location_id = r.dropoff_location_id
            WHERE b.customer_id = %s AND fn.status = 'pending'
            ORDER BY fn.created_at DESC
        """, (customer_id,), fetch=True)
        
    elif session.get("role") == "driver":
        driver_id = session.get("linked_id")
        negotiations = execute_query("""
            SELECT fn.*, b.fare as original_fare, c.full_name as customer_name,
                   vt.type_name, lp.area AS pickup, ld.area AS dropoff
            FROM fare_negotiations fn
            JOIN bookings b ON b.booking_id = fn.booking_id
            JOIN customers c ON c.customer_id = b.customer_id
            JOIN vehicle_types vt ON vt.type_id = b.type_id
            JOIN routes r ON r.route_id = b.route_id
            JOIN locations lp ON lp.location_id = r.pickup_location_id
            JOIN locations ld ON ld.location_id = r.dropoff_location_id
            WHERE fn.driver_id = %s AND fn.status = 'pending'
            ORDER BY fn.created_at DESC
        """, (driver_id,), fetch=True)
    else:
        flash("Access denied.", "danger")
        return redirect(url_for("dashboard"))
    
    return render_template("my_negotiations.html", negotiations=negotiations)

@app.route("/map-booking", methods=["GET", "POST"])
@login_required
def map_booking():
    if request.method == "GET":
        customers = execute_query("SELECT customer_id, full_name, phone FROM customers WHERE is_active=TRUE", fetch=True)
        types = execute_query("SELECT * FROM vehicle_types", fetch=True)
        return render_template("map_booking.html", customers=customers, types=types)
    
    # POST - Handle form submission
    try:
        customer_id = request.form.get("customer_id")
        type_id = request.form.get("type_id")
        booking_type = request.form.get("booking_type", "instant")
        pickup_lat = request.form.get("pickup_lat")
        pickup_lng = request.form.get("pickup_lng")
        dropoff_lat = request.form.get("dropoff_lat")
        dropoff_lng = request.form.get("dropoff_lng")
        scheduled_pickup = request.form.get("scheduled_pickup")
        scheduled_dropoff = request.form.get("scheduled_dropoff")
        
        print(f"Booking Type: {booking_type}")  # Debug
        print(f"Scheduled Pickup: {scheduled_pickup}")  # Debug
        print(f"Scheduled Dropoff: {scheduled_dropoff}")  # Debug
        
        # Validate
        if not all([customer_id, type_id, pickup_lat, dropoff_lat]):
            flash("Please fill all fields and select locations on map.", "danger")
            return redirect(url_for("map_booking"))
        
        # Calculate distance
        from math import radians, sin, cos, sqrt, atan2
        lat1, lon1 = float(pickup_lat), float(pickup_lng)
        lat2, lon2 = float(dropoff_lat), float(dropoff_lng)
        
        R = 6371
        lat1_r, lon1_r, lat2_r, lon2_r = map(radians, [lat1, lon1, lat2, lon2])
        dlat = lat2_r - lat1_r
        dlon = lon2_r - lon1_r
        a = sin(dlat/2)**2 + cos(lat1_r) * cos(lat2_r) * sin(dlon/2)**2
        distance = R * 2 * atan2(sqrt(a), sqrt(1-a))
        
        # Get fare
        vt = execute_query("SELECT base_fare, per_km_rate FROM vehicle_types WHERE type_id=%s", (type_id,), fetch=True)
        if not vt:
            flash("Invalid vehicle type.", "danger")
            return redirect(url_for("map_booking"))
        
        fare = float(vt[0]['base_fare']) + (float(vt[0]['per_km_rate']) * distance)
        
        # Connect to database
        conn = get_connection()
        cursor = conn.cursor()
        
        # Create pickup location
        cursor.execute("""
            INSERT INTO locations (city, area, latitude, longitude) 
            VALUES ('Map Location', CONCAT('Pickup at ', %s, ', ', %s), %s, %s)
        """, (pickup_lat, pickup_lng, pickup_lat, pickup_lng))
        pickup_loc_id = cursor.lastrowid
        
        # Create dropoff location
        cursor.execute("""
            INSERT INTO locations (city, area, latitude, longitude) 
            VALUES ('Map Location', CONCAT('Dropoff at ', %s, ', ', %s), %s, %s)
        """, (dropoff_lat, dropoff_lng, dropoff_lat, dropoff_lng))
        dropoff_loc_id = cursor.lastrowid
        
        # Create route
        estimated_time = int(distance * 3)
        cursor.execute("""
            INSERT INTO routes (pickup_location_id, dropoff_location_id, distance_km, estimated_time) 
            VALUES (%s, %s, %s, %s)
        """, (pickup_loc_id, dropoff_loc_id, distance, estimated_time))
        route_id = cursor.lastrowid
        
        # Create booking - FIXED: Use correct booking_type
        if booking_type == "scheduled":
            # Validate scheduled times
            if not scheduled_pickup or not scheduled_dropoff:
                flash("Please select scheduled pickup and dropoff times.", "danger")
                return redirect(url_for("map_booking"))
            
            cursor.execute("""
                INSERT INTO bookings (customer_id, route_id, type_id, fare, booking_type, scheduled_pickup, scheduled_dropoff, status, driver_response)
                VALUES (%s, %s, %s, %s, 'scheduled', %s, %s, 'pending', 'pending')
            """, (customer_id, route_id, type_id, fare, scheduled_pickup, scheduled_dropoff))
        else:
            cursor.execute("""
                INSERT INTO bookings (customer_id, route_id, type_id, fare, booking_type, status)
                VALUES (%s, %s, %s, %s, 'instant', 'pending')
            """, (customer_id, route_id, type_id, fare))
        
        booking_id = cursor.lastrowid
        print(f"Booking ID: {booking_id}, Type: {booking_type}")  # Debug
        
        # Create payment
        cursor.execute("""
            INSERT INTO payments (booking_id, amount, status) 
            VALUES (%s, %s, 'pending')
        """, (booking_id, fare))
        
        # Auto-assign driver for instant bookings only
        driver_assigned = False
        if booking_type == "instant":
            driver_result = execute_query("""
                SELECT d.driver_id, v.vehicle_id
                FROM drivers d
                JOIN vehicles v ON v.driver_id = d.driver_id
                WHERE d.status = 'available' 
                  AND d.verified = 'approved'
                  AND v.status = 'active'
                  AND v.type_id = %s
                LIMIT 1
            """, (int(type_id),), fetch=True)
            
            if driver_result:
                driver_id = driver_result[0]['driver_id']
                vehicle_id = driver_result[0]['vehicle_id']
                
                cursor.execute("""
                    UPDATE bookings 
                    SET driver_id = %s, vehicle_id = %s, status = 'confirmed' 
                    WHERE booking_id = %s
                """, (driver_id, vehicle_id, booking_id))
                
                cursor.execute("""
                    UPDATE drivers SET status = 'on_trip' 
                    WHERE driver_id = %s
                """, (driver_id,))
                driver_assigned = True
        
        conn.commit()
        cursor.close()
        conn.close()
        
        # Show appropriate message
        if booking_type == "scheduled":
            flash(f"✅ Scheduled booking #{booking_id} created for {scheduled_pickup}! Fare: PKR {fare:,.2f}. Waiting for driver.", "success")
        elif driver_assigned:
            flash(f"✅ Booking #{booking_id} created! Driver assigned. Fare: PKR {fare:,.2f}", "success")
        else:
            flash(f"✅ Booking #{booking_id} created! Fare: PKR {fare:,.2f}. No driver available.", "warning")
        
        if session.get("role") == "customer":
            return redirect(url_for("auth.customer_portal"))
        return redirect(url_for("dashboard"))
        
    except Exception as e:
        import traceback
        print(traceback.format_exc())
        flash(f"Error: {str(e)}", "danger")
        return redirect(url_for("map_booking"))


if __name__ == "__main__":
    app.run(debug=True)