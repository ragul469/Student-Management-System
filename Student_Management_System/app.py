from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "student-management-demo-key"
DB_NAME = "students.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                course TEXT NOT NULL,
                phone TEXT
            )
        """)

@app.route("/")
def index():
    search = request.args.get("search", "").strip()
    with get_db_connection() as conn:
        if search:
            students = conn.execute("""
                SELECT * FROM students
                WHERE name LIKE ? OR email LIKE ? OR course LIKE ?
                ORDER BY id DESC
            """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
        else:
            students = conn.execute(
                "SELECT * FROM students ORDER BY id DESC"
            ).fetchall()
    return render_template("index.html", students=students, search=search)

@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()
        phone = request.form.get("phone", "").strip()

        if not name or not email or not course:
            flash("Name, email and course are required.", "error")
            return render_template("form.html", student=None)

        with get_db_connection() as conn:
            conn.execute(
                "INSERT INTO students (name, email, course, phone) VALUES (?, ?, ?, ?)",
                (name, email, course, phone)
            )
        flash("Student added successfully!", "success")
        return redirect(url_for("index"))
    return render_template("form.html", student=None)

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    with get_db_connection() as conn:
        student = conn.execute(
            "SELECT * FROM students WHERE id = ?", (student_id,)
        ).fetchone()
        if student is None:
            flash("Student not found.", "error")
            return redirect(url_for("index"))

        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            course = request.form.get("course", "").strip()
            phone = request.form.get("phone", "").strip()

            if not name or not email or not course:
                flash("Name, email and course are required.", "error")
                return render_template("form.html", student=student)

            conn.execute("""
                UPDATE students
                SET name = ?, email = ?, course = ?, phone = ?
                WHERE id = ?
            """, (name, email, course, phone, student_id))
        else:
            return render_template("form.html", student=student)

    flash("Student updated successfully!", "success")
    return redirect(url_for("index"))

@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db_connection() as conn:
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    flash("Student deleted.", "success")
    return redirect(url_for("index"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
