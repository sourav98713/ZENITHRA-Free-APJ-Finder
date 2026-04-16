from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"


def db():
    return sqlite3.connect('database.db')


# 🏠 HOME PAGE (APJ VIEW)
@app.route("/")
def home():
    return render_template("home.html", data=get_rooms(), user=session.get("user"))


# 🔐 LOGIN
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form.get("username")
        p = request.form.get("password")

        conn = db()
        cur = conn.cursor()
        cur.execute("SELECT username, role FROM users WHERE username=? AND password=?", (u,p))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = user[0]
            session["role"] = user[1]
            return redirect("/")
        else:
            return "❌ Invalid login"

    return render_template("login.html")


# 🔓 LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# 🧠 GET ROOM STATUS
def get_rooms():
    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM rooms")
    rooms = cur.fetchall()

    now = datetime.now().strftime("%H:%M")
    result = []

    for r in rooms:
        cur.execute("""
        SELECT subject, booked_by FROM schedule
        WHERE room_id=? AND start_time<=? AND end_time>=?
        """,(r[0],now,now))

        data = cur.fetchone()

        if data:
            result.append({
                "name": r[1],
                "status": "Occupied",
                "subject": data[0],
                "by": data[1]
            })
        else:
            result.append({
                "name": r[1],
                "status": "Free"
            })

    conn.close()
    return result


# 🧑‍💻 DASHBOARD (LOGIN REQUIRED)
@app.route("/dashboard", methods=["GET","POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    msg = ""

    if request.method == "POST":
        room_id = request.form.get("room_id")
        start = request.form.get("start")
        end = request.form.get("end")
        subject = request.form.get("subject")

        conn = db()
        cur = conn.cursor()

        # Check conflict
        cur.execute("""
        SELECT * FROM schedule
        WHERE room_id=? AND NOT (end_time<=? OR start_time>=?)
        """,(room_id,start,end))

        if cur.fetchone():
            # Suggest free rooms
            cur.execute("SELECT id,name FROM rooms")
            rooms = cur.fetchall()

            free = []
            for r in rooms:
                cur.execute("""
                SELECT * FROM schedule
                WHERE room_id=? AND NOT (end_time<=? OR start_time>=?)
                """,(r[0],start,end))

                if not cur.fetchone():
                    free.append(r[1])

            msg = "❌ Busy! Try: " + ", ".join(free)

        else:
            cur.execute("""
            INSERT INTO schedule (room_id,start_time,end_time,subject,booked_by)
            VALUES (?,?,?,?,?)
            """,(room_id,start,end,subject,session["user"]))
            conn.commit()
            msg = "✅ Booked!"

        conn.close()

    conn = db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM rooms")
    rooms = cur.fetchall()
    conn.close()

    return render_template("dashboard.html", rooms=rooms, msg=msg, role=session.get("role"))


# ➕ ADD CR (ADMIN ONLY)
@app.route("/add_user", methods=["POST"])
def add_user():
    if session.get("role") != "admin":
        return "❌ Only admin allowed"

    username = request.form.get("username")
    password = request.form.get("password")

    conn = db()
    cur = conn.cursor()

    try:
        cur.execute("INSERT INTO users (username,password,role) VALUES (?,?, 'cr')",(username,password))
        conn.commit()
    except:
        return "❌ User exists"

    conn.close()
    return redirect("/dashboard")


if __name__ == "__main__":
    app.run(debug=True)



# python check_users.py