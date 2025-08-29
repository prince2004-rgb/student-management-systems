
from database import get_db
from datetime import date
from werkzeug.security import generate_password_hash, check_password_hash

def register_student(name, clas, roll, email, phone, username, password, total_fee):
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("""INSERT INTO students (name, class, roll, email, phone, username, password_hash, total_fee)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (name, clas, roll, email, phone, username, generate_password_hash(password), total_fee))
        db.commit()
        db.close()
        return True, "Student registered."
    except Exception as e:
        return False, f"Registration failed: {e}"

def login_user(username, password):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM students WHERE username = ?", (username,))
    row = cur.fetchone()
    db.close()
    if row and check_password_hash(row["password_hash"], password):
        return {"id": row["id"], "name": row["name"]}
    return None

def mark_attendance(student_id, dt, status):
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)", (student_id, dt, status))
        db.commit()
        db.close()
        return True, f"Attendance marked {status} for {dt}."
    except Exception as e:
        return False, f"Failed to mark attendance: {e}"

def pay_fee(student_id, amount):
    try:
        dt = date.today().isoformat()
        db = get_db()
        cur = db.cursor()
        cur.execute("INSERT INTO payments (student_id, amount, date) VALUES (?, ?, ?)", (student_id, amount, dt))
        db.commit()
        db.close()
        return True, f"Payment of ₹{amount} recorded."
    except Exception as e:
        return False, f"Payment failed: {e}"

def attendance_report(student_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT date, status FROM attendance WHERE student_id = ? ORDER BY date DESC", (student_id,))
    rows = [{"date": r["date"], "status": r["status"]} for r in cur.fetchall()]
    db.close()
    return rows

def fee_status_report(student_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT total_fee FROM students WHERE id = ?", (student_id,))
    tf_row = cur.fetchone()
    total_fee = tf_row["total_fee"] if tf_row else 0
    cur.execute("SELECT SUM(amount) AS paid FROM payments WHERE student_id = ?", (student_id,))
    paid = cur.fetchone()["paid"] or 0
    cur.execute("SELECT amount, date FROM payments WHERE student_id = ? ORDER BY date DESC", (student_id,))
    payments = [{"amount": r["amount"], "date": r["date"]} for r in cur.fetchall()]
    db.close()
    balance = max(total_fee - paid, 0)
    return paid, balance, payments