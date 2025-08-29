
from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import initialize_db, get_db
from models import register_student, login_user, mark_attendance, pay_fee, attendance_report, fee_status_report
from datetime import date

app = Flask(__name__)
app.config["SECRET_KEY"] = "supersecretkey"  # change in production

# Initialize DB when app starts
initialize_db()

@app.route("/")
def home():
    # If already logged in, go to dashboard
    if "student_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register_page():
    if request.method == "POST":
        name = request.form["name"].strip()
        clas = request.form["clas"].strip()
        roll = request.form["roll"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        username = request.form["username"].strip()
        password = request.form["password"]
        total_fee = request.form.get("total_fee", "0").strip()
        try:
            total_fee_val = int(total_fee) if total_fee else 0
        except ValueError:
            flash("Total fee must be a number.", "error")
            return render_template("register.html")

        ok, msg = register_student(name, clas, roll, email, phone, username, password, total_fee_val)
        if ok:
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login_page"))
        else:
            flash(msg, "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        user = login_user(username, password)
        if user:
            session["student_id"] = user["id"]
            session["student_name"] = user["name"]
            flash(f"Welcome, {user['name']}!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password.", "error")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "student_id" not in session:
        return redirect(url_for("login_page"))
    sid = session["student_id"]
    name = session["student_name"]
    att = attendance_report(sid)  # list of dicts
    paid, balance, payments = fee_status_report(sid)
    return render_template("dashboard.html", name=name, att=att, paid=paid, balance=balance, payments=payments)

@app.route("/attendance", methods=["POST"])
def attendance_post():
    if "student_id" not in session:
        return redirect(url_for("login_page"))
    status = request.form.get("status")
    if status not in {"Present", "Absent"}:
        flash("Invalid attendance status.", "error")
    else:
        ok, msg = mark_attendance(session["student_id"], date.today().isoformat(), status)
        flash(msg, "success" if ok else "error")
    return redirect(url_for("dashboard"))

@app.route("/pay", methods=["POST"])
def pay_post():
    if "student_id" not in session:
        return redirect(url_for("login_page"))
    amt_str = request.form.get("amount", "0").strip()
    try:
        amount = int(amt_str)
    except ValueError:
        flash("Amount must be a number.", "error")
        return redirect(url_for("dashboard"))
    ok, msg = pay_fee(session["student_id"], amount)
    flash(msg, "success" if ok else "error")
    return redirect(url_for("dashboard"))

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("home"))

if __name__ == "__main__":
    # Bind to all interfaces so you can test from phone on same Wi‑Fi if desired
    app.run(debug=True, host="0.0.0.0", port=8080)