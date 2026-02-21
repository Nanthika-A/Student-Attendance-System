from flask import Flask, render_template

app = Flask(__name__)

import sqlite3

def init_db():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    # Create students table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        roll_no TEXT NOT NULL,
        department TEXT NOT NULL
    )
    """)

    # Create attendance table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        date TEXT,
        status TEXT,
        FOREIGN KEY(student_id) REFERENCES students(id)
    )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("index.html")


from flask import request, redirect, url_for

@app.route("/add_student", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        roll_no = request.form["roll_no"]
        department = request.form["department"]

        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (name, roll_no, department) VALUES (?, ?, ?)",
            (name, roll_no, department)
        )
        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    return render_template("add_student.html")

@app.route("/view_students")
def view_students():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    conn.close()

    return render_template("view_students.html", students=students)

@app.route("/mark_attendance", methods=["GET", "POST"])
def mark_attendance():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    # Fetch all students for dropdown
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    if request.method == "POST":
        student_id = request.form["student_id"]
        date = request.form["date"]
        status = request.form["status"]

        cursor.execute(
            "INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
            (student_id, date, status)
        )
        conn.commit()
        conn.close()
        return redirect(url_for("home"))

    conn.close()
    return render_template("mark_attendance.html", students=students)

@app.route("/view_attendance")
def view_attendance():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT students.name, students.roll_no, attendance.date, attendance.status
        FROM attendance
        JOIN students ON attendance.student_id = students.id
    """)

    records = cursor.fetchall()
    conn.close()

    return render_template("view_attendance.html", records=records)

if __name__ == "__main__":
    app.run(debug=True)