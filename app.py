import random
import string
from datetime import date, datetime, timedelta
from functools import wraps

import mysql.connector
from flask import (Flask, flash, g, redirect, render_template, request,
                    session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from config import Config

app = Flask(__name__)
app.config.from_object(Config)


# ----------------------------------------------------------------------
# Database helpers
# ----------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = mysql.connector.connect(
            host=app.config["MYSQL_HOST"],
            port=app.config["MYSQL_PORT"],
            user=app.config["MYSQL_USER"],
            password=app.config["MYSQL_PASSWORD"],
            database=app.config["MYSQL_DB"],
        )
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=None, fetchone=False, commit=False):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(sql, params or ())
    result = None
    if commit:
        db.commit()
        result = cur.lastrowid
    else:
        result = cur.fetchone() if fetchone else cur.fetchall()
    cur.close()
    return result


# ----------------------------------------------------------------------
# Auth helpers
# ----------------------------------------------------------------------
def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in to continue.", "error")
            return redirect(url_for("signin", next=request.path))
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_user():
    user = None
    if session.get("user_id"):
        user = query("SELECT id, full_name, email FROM users WHERE id=%s",
                      (session["user_id"],), fetchone=True)
    return {"current_user": user, "current_year": datetime.now().year}


def generate_ticket_code():
    return "UE-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


# ----------------------------------------------------------------------
# Public pages
# ----------------------------------------------------------------------
@app.route("/")
def home():
    categories = query("SELECT * FROM categories ORDER BY name")
    top_workers = query("""
        SELECT * FROM workers WHERE is_active = 1
        ORDER BY rating DESC, jobs_completed DESC LIMIT 4
    """)
    stats = {
        "professionals": query("SELECT COUNT(*) AS c FROM workers", fetchone=True)["c"],
        "services": query("SELECT COUNT(*) AS c FROM services", fetchone=True)["c"],
        "bookings": query("SELECT COUNT(*) AS c FROM bookings", fetchone=True)["c"] + 3400,
    }
    return render_template("home.html", categories=categories, top_workers=top_workers, stats=stats)


@app.route("/about")
def about():
    return render_template("about.html")


# ----------------------------------------------------------------------
# Sign up / sign in / sign out
# ----------------------------------------------------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if session.get("user_id"):
        return redirect(url_for("services"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        errors = []
        if not full_name or len(full_name) < 2:
            errors.append("Please enter your full name.")
        if not email or "@" not in email:
            errors.append("Please enter a valid email address.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if password != confirm:
            errors.append("Passwords do not match.")

        if not errors:
            existing = query("SELECT id FROM users WHERE email=%s", (email,), fetchone=True)
            if existing:
                errors.append("An account with that email already exists.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("signup.html", form=request.form)

        password_hash = generate_password_hash(password)
        query(
            "INSERT INTO users (full_name, email, password_hash, phone, address) "
            "VALUES (%s, %s, %s, %s, %s)",
            (full_name, email, password_hash, phone, address),
            commit=True,
        )
        flash("Account created! Sign in to start booking.", "success")
        return redirect(url_for("signin"))

    return render_template("signup.html", form={})


@app.route("/signin", methods=["GET", "POST"])
def signin():
    if session.get("user_id"):
        return redirect(url_for("services"))

    next_url = request.args.get("next") or request.form.get("next")

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = query("SELECT * FROM users WHERE email=%s", (email,), fetchone=True)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            flash(f"Welcome back, {user['full_name'].split(' ')[0]}!", "success")
            return redirect(next_url or url_for("services"))

        flash("That email and password don't match our records.", "error")

    return render_template("signin.html", next=next_url)


@app.route("/signout")
def signout():
    session.clear()
    flash("You've been signed out.", "success")
    return redirect(url_for("home"))


# ----------------------------------------------------------------------
# Services & workers
# ----------------------------------------------------------------------
@app.route("/services")
def services():
    search = request.args.get("q", "").strip()
    category_slug = request.args.get("category", "").strip()

    sql = """
        SELECT s.*, c.name AS category_name, c.slug AS category_slug, c.icon AS category_icon,
               (SELECT COUNT(*) FROM worker_services ws WHERE ws.service_id = s.id) AS worker_count
        FROM services s
        JOIN categories c ON c.id = s.category_id
        WHERE 1=1
    """
    params = []
    if search:
        sql += " AND (s.name LIKE %s OR s.description LIKE %s OR c.name LIKE %s)"
        like = f"%{search}%"
        params += [like, like, like]
    if category_slug:
        sql += " AND c.slug = %s"
        params.append(category_slug)
    sql += " ORDER BY c.name, s.name"

    results = query(sql, params)
    categories = query("SELECT * FROM categories ORDER BY name")

    return render_template(
        "services.html", services=results, categories=categories,
        search=search, active_category=category_slug
    )


@app.route("/services/<slug>/workers")
def service_workers(slug):
    service = query("""
        SELECT s.*, c.name AS category_name, c.slug AS category_slug
        FROM services s JOIN categories c ON c.id = s.category_id
        WHERE s.slug = %s
    """, (slug,), fetchone=True)

    if not service:
        flash("That service could not be found.", "error")
        return redirect(url_for("services"))

    sort = request.args.get("sort", "rating")
    order_map = {
        "rating": "w.rating DESC",
        "price_low": "w.price_per_hour ASC",
        "price_high": "w.price_per_hour DESC",
        "experience": "w.years_experience DESC",
    }
    order_by = order_map.get(sort, order_map["rating"])

    workers = query(f"""
        SELECT w.* FROM workers w
        JOIN worker_services ws ON ws.worker_id = w.id
        WHERE ws.service_id = %s AND w.is_active = 1
        ORDER BY {order_by}
    """, (service["id"],))

    return render_template("service_workers.html", service=service, workers=workers, sort=sort)


# ----------------------------------------------------------------------
# Booking
# ----------------------------------------------------------------------
@app.route("/book/<int:worker_id>/<int:service_id>", methods=["GET", "POST"])
@login_required
def book_service(worker_id, service_id):
    worker = query("SELECT * FROM workers WHERE id=%s", (worker_id,), fetchone=True)
    service = query("""
        SELECT s.*, c.name AS category_name FROM services s
        JOIN categories c ON c.id = s.category_id WHERE s.id=%s
    """, (service_id,), fetchone=True)
    offers = query("SELECT 1 FROM worker_services WHERE worker_id=%s AND service_id=%s",
                    (worker_id, service_id), fetchone=True)

    if not worker or not service or not offers:
        flash("That booking combination is not available.", "error")
        return redirect(url_for("services"))

    min_date = date.today().strftime("%Y-%m-%d")
    max_date = (date.today() + timedelta(days=60)).strftime("%Y-%m-%d")

    if request.method == "POST":
        booking_date = request.form.get("booking_date", "")
        booking_time = request.form.get("booking_time", "")
        address = request.form.get("address", "").strip()
        notes = request.form.get("notes", "").strip()

        errors = []
        if not booking_date:
            errors.append("Please choose a date.")
        if not booking_time:
            errors.append("Please choose a time slot.")
        if not address:
            errors.append("Please enter the service address.")

        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("book_service.html", worker=worker, service=service,
                                    min_date=min_date, max_date=max_date, form=request.form)

        hours = service["duration_minutes"] / 60
        total_price = round(float(worker["price_per_hour"]) * hours, 2)
        ticket_code = generate_ticket_code()

        booking_id = query(
            """INSERT INTO bookings
               (ticket_code, user_id, worker_id, service_id, booking_date, booking_time,
                address, notes, status, total_price)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'pending',%s)""",
            (ticket_code, session["user_id"], worker_id, service_id, booking_date,
             booking_time, address, notes, total_price),
            commit=True,
        )
        return redirect(url_for("booking_confirmation", booking_id=booking_id))

    return render_template("book_service.html", worker=worker, service=service,
                            min_date=min_date, max_date=max_date, form={})


@app.route("/booking/<int:booking_id>/confirmation")
@login_required
def booking_confirmation(booking_id):
    booking = query("""
        SELECT b.*, w.full_name AS worker_name, w.phone AS worker_phone,
               s.name AS service_name,
               DATE_FORMAT(b.booking_date, '%b %d, %Y') AS date_display,
               TIME_FORMAT(b.booking_time, '%h:%i %p') AS time_display
        FROM bookings b
        JOIN workers w ON w.id = b.worker_id
        JOIN services s ON s.id = b.service_id
        WHERE b.id=%s AND b.user_id=%s
    """, (booking_id, session["user_id"]), fetchone=True)

    if not booking:
        flash("Booking not found.", "error")
        return redirect(url_for("profile"))

    return render_template("booking_confirmation.html", booking=booking)


@app.route("/booking/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel_booking(booking_id):
    booking = query("SELECT * FROM bookings WHERE id=%s AND user_id=%s",
                     (booking_id, session["user_id"]), fetchone=True)
    if not booking:
        flash("Booking not found.", "error")
    elif booking["status"] in ("completed", "cancelled"):
        flash("This booking can no longer be cancelled.", "error")
    else:
        query("UPDATE bookings SET status='cancelled' WHERE id=%s", (booking_id,), commit=True)
        flash("Booking cancelled.", "success")
    return redirect(url_for("profile"))


# ----------------------------------------------------------------------
# Profile
# ----------------------------------------------------------------------
@app.route("/profile")
@login_required
def profile():
    user = query("SELECT * FROM users WHERE id=%s", (session["user_id"],), fetchone=True)

    bookings = query("""
        SELECT b.*, w.full_name AS worker_name, w.avatar_seed, s.name AS service_name,
               DATE_FORMAT(b.booking_date, '%b %d') AS date_display,
               DATE_FORMAT(b.booking_date, '%Y') AS year_display,
               TIME_FORMAT(b.booking_time, '%h:%i %p') AS time_display,
               EXISTS(SELECT 1 FROM reviews r WHERE r.booking_id = b.id) AS reviewed
        FROM bookings b
        JOIN workers w ON w.id = b.worker_id
        JOIN services s ON s.id = b.service_id
        WHERE b.user_id = %s
        ORDER BY b.booking_date DESC, b.booking_time DESC
    """, (session["user_id"],))

    upcoming = [b for b in bookings if b["status"] in ("pending", "confirmed", "in_progress")]
    past = [b for b in bookings if b["status"] in ("completed", "cancelled")]

    summary = {
        "total": len(bookings),
        "upcoming": len(upcoming),
        "completed": len([b for b in bookings if b["status"] == "completed"]),
    }

    return render_template("profile.html", user=user, upcoming=upcoming, past=past, summary=summary)


@app.route("/booking/<int:booking_id>/review", methods=["POST"])
@login_required
def submit_review(booking_id):
    booking = query("SELECT * FROM bookings WHERE id=%s AND user_id=%s",
                     (booking_id, session["user_id"]), fetchone=True)
    if not booking or booking["status"] != "completed":
        flash("You can only review completed bookings.", "error")
        return redirect(url_for("profile"))

    existing = query("SELECT id FROM reviews WHERE booking_id=%s", (booking_id,), fetchone=True)
    if existing:
        flash("You've already reviewed this booking.", "error")
        return redirect(url_for("profile"))

    rating = int(request.form.get("rating", 5))
    comment = request.form.get("comment", "").strip()

    query(
        "INSERT INTO reviews (booking_id, user_id, worker_id, rating, comment) VALUES (%s,%s,%s,%s,%s)",
        (booking_id, session["user_id"], booking["worker_id"], rating, comment),
        commit=True,
    )
    flash("Thanks for your feedback!", "success")
    return redirect(url_for("profile"))


# ----------------------------------------------------------------------
# Error handlers
# ----------------------------------------------------------------------
@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
