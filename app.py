"""
app.py
Flask web application for the Student Management System.
Run with: python app.py
Then open your browser to: http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, redirect, url_for, flash
import db

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-if-deploying"  # needed for flash messages

# Change this to your own college/institute name - it appears in the header of every page
INSTITUTE_NAME = "Karnatak College"

db.initialize_database()


@app.context_processor
def inject_institute_name():
    """Makes INSTITUTE_NAME available in every template automatically."""
    return {"institute_name": INSTITUTE_NAME}


@app.route("/")
def index():
    """Home page - lists all students, supports search via ?q=roll_number"""
    query = request.args.get("q", "").strip()
    if query:
        result = db.search_student(query)
        students = [result] if result else []
    else:
        students = db.view_all_students()
    return render_template("index.html", students=students, query=query)


@app.route("/add", methods=["GET", "POST"])
def add_student():
    """Add a new student"""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        roll_number = request.form.get("roll_number", "").strip()
        course = request.form.get("course", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()

        success, message = db.add_student(name, roll_number, course, email, phone)
        flash(message, "success" if success else "error")
        if success:
            return redirect(url_for("index"))
        return render_template("add_student.html", form=request.form)

    return render_template("add_student.html", form={})


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    """Edit an existing student"""
    student = db.get_student_by_id(student_id)
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        roll_number = student[2]  # roll number doesn't change, used as the lookup key
        name = request.form.get("name", "").strip()
        course = request.form.get("course", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()

        success, message = db.update_student(roll_number, name, course, email, phone)
        flash(message, "success" if success else "error")
        if success:
            return redirect(url_for("index"))

    return render_template("edit_student.html", student=student)


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    """Delete a student"""
    student = db.get_student_by_id(student_id)
    if student is None:
        flash("Student not found.", "error")
        return redirect(url_for("index"))

    success, message = db.delete_student(student[2])  # student[2] = roll_number
    flash(message, "success" if success else "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)