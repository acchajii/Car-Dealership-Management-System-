
import os
import certifi
from datetime import datetime, date
from functools import wraps
from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

app.secret_key = os.getenv(
    "SECRET_KEY",
    "change-this-secret-key-before-deployment"
)


# DATABASE CONNECTION



# TIDB CLOUD DATABASE CONNECTION

def get_db():
    return mysql.connector.connect(
        host="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        port=4000,
        user="3px5sx8gkE8BAu6.root",
        password=os.environ["DB_PASSWORD"],
        database="drivehub_db",

        # SSL certificate verification
        ssl_ca=certifi.where(),
        ssl_verify_cert=True,
        ssl_verify_identity=True,

        connection_timeout=20
    )




# DATABASE QUERY FUNCTION
def query_db(sql, params=(), one=False, commit=False):
    conn = get_db()
    cur = conn.cursor(dictionary=True)

    try:
        cur.execute(sql, params)

        if commit:
            conn.commit()
            return cur.lastrowid

        return cur.fetchone() if one else cur.fetchall()

    finally:
        cur.close()
        conn.close()


# LOGIN REQUIRED DECORATOR
def login_required(role=None):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):

            if not session.get("user_id"):
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("login"))

            if role and session.get("role") not in (
                [role] if isinstance(role, str) else role
            ):
                abort(403)

            return fn(*args, **kwargs)

        return wrapped
    return decorator


# GLOBAL VARIABLES
@app.context_processor
def inject_globals():
    return {"current_year": datetime.now().year}


# HOME PAGE
@app.route("/")
def home():
    cars = query_db(
        "SELECT * FROM cars WHERE status='Available' ORDER BY id DESC LIMIT 6"
    )

    return render_template("index.html", cars=cars)


# CAR LISTING
@app.route("/cars")
def cars():
    search = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()

    sql = "SELECT * FROM cars WHERE status='Available'"
    params = []

    if search:
        sql += " AND (name LIKE %s OR brand LIKE %s OR model LIKE %s)"
        params += [f"%{search}%"] * 3

    if category:
        sql += " AND category=%s"
        params.append(category)

    sql += " ORDER BY price ASC"

    rows = query_db(sql, tuple(params))

    return render_template(
        "cars.html",
        cars=rows,
        q=search,
        category=category
    )


# CAR DETAILS
@app.route("/car/<int:car_id>")
def car_detail(car_id):
    car = query_db(
        "SELECT * FROM cars WHERE id=%s",
        (car_id,),
        one=True
    )

    if not car:
        abort(404)

    return render_template("car_detail.html", car=car)


# CUSTOMER REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        phone = request.form.get("phone", "").strip()

        if len(password) < 6:
            flash(
                "Password must contain at least 6 characters.",
                "danger"
            )

        else:
            try:
                query_db(
                    """INSERT INTO users
                    (name,email,password_hash,phone,role)
                    VALUES(%s,%s,%s,%s,'customer')""",
                    (
                        name,
                        email,
                        generate_password_hash(password),
                        phone
                    ),
                    commit=True
                )

                flash(
                    "Account created. Please sign in.",
                    "success"
                )

                return redirect(url_for("login"))

            except Error:
                flash(
                    "That email is already registered, or the database is unavailable.",
                    "danger"
                )

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()

        user = query_db(
            "SELECT * FROM users WHERE email=%s",
            (email,),
            one=True
        )

        if user and check_password_hash(
            user["password_hash"],
            request.form["password"]
        ):

            session.clear()

            session.update(
                user_id=user["id"],
                name=user["name"],
                role=user["role"]
            )

            flash(
                f"Welcome back, {user['name'].split()[0]}!",
                "success"
            )

            if user["role"] in ("admin", "staff"):
                return redirect(url_for("dashboard"))

            return redirect(url_for("home"))

        flash("Incorrect email or password.", "danger")

    return render_template("login.html")


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()

    flash("You have been signed out.", "info")

    return redirect(url_for("home"))


# TEST DRIVE BOOKING
@app.route("/test-drive/<int:car_id>", methods=["GET", "POST"])
@login_required()
def test_drive(car_id):

    car = query_db(
        "SELECT * FROM cars WHERE id=%s AND status='Available'",
        (car_id,),
        one=True
    )

    if not car:
        abort(404)

    if request.method == "POST":

        when = request.form["drive_date"]
        notes = request.form.get("notes", "").strip()

        if when < date.today().isoformat():

            flash(
                "Please choose today or a future date.",
                "danger"
            )

        else:

            query_db(
                """INSERT INTO test_drives
                (user_id,car_id,drive_date,notes,status)
                VALUES(%s,%s,%s,%s,'Requested')""",
                (
                    session["user_id"],
                    car_id,
                    when,
                    notes
                ),
                commit=True
            )

            flash(
                "Test drive request submitted. Our team will contact you to confirm.",
                "success"
            )

            return redirect(url_for("my_activity"))

    return render_template(
        "test_drive.html",
        car=car,
        today=date.today().isoformat()
    )


# CUSTOMER ACTIVITY
@app.route("/my-activity")
@login_required()
def my_activity():

    drives = query_db(
        """SELECT td.*, c.name AS car_name
        FROM test_drives td
        JOIN cars c ON c.id=td.car_id
        WHERE td.user_id=%s
        ORDER BY td.created_at DESC""",
        (session["user_id"],)
    )

    orders = query_db(
        """SELECT o.*, c.name AS car_name
        FROM orders o
        JOIN cars c ON c.id=o.car_id
        WHERE o.user_id=%s
        ORDER BY o.created_at DESC""",
        (session["user_id"],)
    )

    return render_template(
        "my_activity.html",
        drives=drives,
        orders=orders
    )


# CHECKOUT
@app.route("/checkout/<int:car_id>", methods=["GET", "POST"])
@login_required()
def checkout(car_id):

    car = query_db(
        "SELECT * FROM cars WHERE id=%s AND status='Available'",
        (car_id,),
        one=True
    )

    if not car:
        abort(404)

    if request.method == "POST":

        method = request.form.get("payment_method")

        if method not in ("NetBanking", "Card"):

            flash(
                "Please select a payment method.",
                "danger"
            )

        else:

            # Academic demonstration only.
            # No real payment is processed.

            order_id = query_db(
                """INSERT INTO orders
                (user_id,car_id,amount,payment_method,payment_status)
                VALUES(%s,%s,%s,%s,'Paid')""",
                (
                    session["user_id"],
                    car_id,
                    car["price"],
                    method
                ),
                commit=True
            )

            query_db(
                "UPDATE cars SET status='Sold' WHERE id=%s",
                (car_id,),
                commit=True
            )

            return redirect(
                url_for("receipt", order_id=order_id)
            )

    return render_template("checkout.html", car=car)


# BILL / RECEIPT
@app.route("/receipt/<int:order_id>")
@login_required()
def receipt(order_id):

    order = query_db(
        """SELECT o.*, c.name AS car_name, c.brand,
        u.name AS customer_name, u.email
        FROM orders o
        JOIN cars c ON c.id=o.car_id
        JOIN users u ON u.id=o.user_id
        WHERE o.id=%s""",
        (order_id,),
        one=True
    )

    if not order or (
        session["role"] == "customer"
        and order["user_id"] != session["user_id"]
    ):
        abort(404)

    return render_template("receipt.html", order=order)


# ADMIN DASHBOARD
@app.route("/dashboard")
@login_required(["admin", "staff"])
def dashboard():

    stats = query_db(
        """SELECT COUNT(*) AS total_orders,
        COALESCE(SUM(amount),0) AS revenue,
        COALESCE(SUM(amount-cost_price),0) AS profit
        FROM orders""",
        one=True
    )

    available = query_db(
        "SELECT COUNT(*) AS n FROM cars WHERE status='Available'",
        one=True
    )["n"]

    daily = query_db(
        """SELECT DATE(created_at) AS sale_day,
        COUNT(*) AS cars_sold,
        SUM(amount) AS revenue,
        SUM(amount-cost_price) AS profit
        FROM orders
        GROUP BY DATE(created_at)
        ORDER BY sale_day DESC LIMIT 14"""
    )

    recent = query_db(
        """SELECT o.id,o.created_at,o.amount,o.payment_method,
        u.name AS customer,c.name AS car_name
        FROM orders o
        JOIN users u ON u.id=o.user_id
        JOIN cars c ON c.id=o.car_id
        ORDER BY o.created_at DESC LIMIT 8"""
    )

    inventory = query_db(
        "SELECT * FROM cars ORDER BY id DESC"
    )

    return render_template(
        "dashboard.html",
        stats=stats,
        available=available,
        daily=daily,
        recent=recent,
        inventory=inventory
    )


# ADD CAR
@app.route("/admin/cars/add", methods=["POST"])
@login_required("admin")
def add_car():

    data = (
        request.form["name"],
        request.form["brand"],
        request.form["model"],
        request.form["category"],
        request.form["year"],
        request.form["price"],
        request.form["cost_price"],
        request.form["image_url"],
        request.form["description"]
    )

    query_db(
        """INSERT INTO cars
        (name,brand,model,category,year,price,cost_price,
        image_url,description,status)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,'Available')""",
        data,
        commit=True
    )

    flash("Vehicle added to inventory.", "success")

    return redirect(url_for("dashboard"))


# UPDATE CAR STATUS
@app.route("/admin/car/<int:car_id>/status", methods=["POST"])
@login_required("admin")
def update_car_status(car_id):

    status = request.form.get("status")

    if status not in ("Available", "Reserved", "Sold"):
        abort(400)

    query_db(
        "UPDATE cars SET status=%s WHERE id=%s",
        (status, car_id),
        commit=True
    )

    flash("Inventory status updated.", "success")

    return redirect(url_for("dashboard"))


# ADMIN TEST DRIVE MANAGEMENT
@app.route("/admin/test-drives")
@login_required(["admin", "staff"])
def manage_drives():

    drives = query_db(
        """SELECT td.*,u.name AS customer,u.phone,
        c.name AS car_name
        FROM test_drives td
        JOIN users u ON u.id=td.user_id
        JOIN cars c ON c.id=td.car_id
        ORDER BY td.drive_date DESC"""
    )

    return render_template(
        "manage_drives.html",
        drives=drives
    )


# UPDATE TEST DRIVE STATUS
@app.route("/admin/test-drive/<int:drive_id>", methods=["POST"])
@login_required(["admin", "staff"])
def update_drive(drive_id):

    status = request.form.get("status")

    if status not in (
        "Requested",
        "Confirmed",
        "Completed",
        "Cancelled"
    ):
        abort(400)

    query_db(
        "UPDATE test_drives SET status=%s WHERE id=%s",
        (status, drive_id),
        commit=True
    )

    flash("Test drive status updated.", "success")

    return redirect(url_for("manage_drives"))


# APPLICATION START
if __name__ == "__main__":
    app.run(debug=True)
