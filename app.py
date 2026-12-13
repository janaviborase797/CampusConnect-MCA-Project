from flask import Flask, request, redirect, url_for, flash
import sqlite3
from pathlib import Path
from markupsafe import Markup
from flask import render_template_string

app = Flask(__name__)
app.secret_key = "campusconnect-demo-key"
DB_NAME = Path(__file__).with_name("campusconnect.db")

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            course TEXT NOT NULL,
            percentage REAL NOT NULL,
            skills TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            min_percentage REAL NOT NULL,
            required_skills TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            job_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Applied',
            UNIQUE(student_id, job_id),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY(job_id) REFERENCES jobs(id) ON DELETE CASCADE
        );
        """)
        # Add demonstration data only when the database is empty.
        if db.execute("SELECT COUNT(*) FROM students").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO students(name,email,course,percentage,skills) VALUES(?,?,?,?,?)",
                [
                    ("Aarav Patil", "aarav@example.com", "MCA", 82, "Python, SQL, HTML, CSS"),
                    ("Priya Sharma", "priya@example.com", "MCA", 91, "Python, Java, SQL, Flask"),
                    ("Rohan Deshmukh", "rohan@example.com", "MCA", 68, "C, C++, HTML")
                ]
            )
        if db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0:
            db.executemany(
                "INSERT INTO jobs(company,role,min_percentage,required_skills) VALUES(?,?,?,?)",
                [
                    ("TechNova", "Python Developer", 70, "Python, SQL, Flask"),
                    ("DataSphere", "Junior Data Analyst", 75, "Python, SQL, Excel"),
                    ("WebCraft", "Web Developer Trainee", 60, "HTML, CSS, JavaScript")
                ]
            )

BASE = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} | CampusConnect</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
body{background:#f4f7fb;color:#172033}.navbar{background:#14213d}
.navbar-brand{font-weight:800;letter-spacing:.3px}.hero{background:linear-gradient(120deg,#14213d,#315c9b);color:white;border-radius:18px}
.card{border:0;border-radius:15px;box-shadow:0 5px 18px #18284812}
.metric{font-size:2rem;font-weight:800}.muted{color:#68758b}.btn-primary{background:#315c9b;border-color:#315c9b}
.table thead{background:#edf2f9}.pill{background:#e8effa;color:#244d85;padding:5px 10px;border-radius:20px;font-size:.82rem}
</style>
</head>
<body>
<nav class="navbar navbar-expand-lg navbar-dark">
<div class="container"><a class="navbar-brand" href="/">CampusConnect</a>
<div class="navbar-nav ms-auto">
<a class="nav-link" href="/">Dashboard</a><a class="nav-link" href="/students">Students</a>
<a class="nav-link" href="/jobs">Jobs</a><a class="nav-link" href="/applications">Applications</a>
</div></div></nav>
<main class="container py-4">
{% with messages = get_flashed_messages() %}{% if messages %}
{% for message in messages %}<div class="alert alert-info alert-dismissible fade show">{{ message }}<button class="btn-close" data-bs-dismiss="alert"></button></div>{% endfor %}
{% endif %}{% endwith %}
{{ content }}
</main>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body></html>
"""

def page(title, template, **context):
    inner = render_template_string(template, **context)
    return render_template_string(BASE, title=title, content=Markup(inner))

def skill_list(value):
    return [x.strip().lower() for x in value.split(",") if x.strip()]

def match_score(student_skills, required_skills):
    required = skill_list(required_skills)
    if not required:
        return 100
    student = set(skill_list(student_skills))
    matched = sum(1 for skill in required if skill in student)
    return round((matched / len(required)) * 100)

@app.route("/")
def dashboard():
    with get_db() as db:
        students = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        jobs = db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        applications = db.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
        selected = db.execute("SELECT COUNT(*) FROM applications WHERE status='Selected'").fetchone()[0]
        recent = db.execute("""
            SELECT a.id, s.name, j.company, j.role, a.status
            FROM applications a JOIN students s ON s.id=a.student_id
            JOIN jobs j ON j.id=a.job_id ORDER BY a.id DESC LIMIT 5
        """).fetchall()
    content = """
    <section class="hero p-4 p-md-5 mb-4">
      <h1 class="fw-bold">Student Placement Dashboard</h1>
      <p class="mb-0">Manage student profiles, job opportunities and placement progress in one place.</p>
    </section>
    <div class="row g-3 mb-4">
      {% for label,value in [('Students',students),('Available Jobs',jobs),('Applications',applications),('Selected',selected)] %}
      <div class="col-6 col-lg-3"><div class="card p-3"><div class="muted">{{label}}</div><div class="metric">{{value}}</div></div></div>
      {% endfor %}
    </div>
    <div class="card p-4">
      <div class="d-flex justify-content-between align-items-center mb-3"><h4 class="mb-0">Recent Applications</h4><a href="/applications">View all</a></div>
      {% if recent %}<div class="table-responsive"><table class="table align-middle">
      <thead><tr><th>Student</th><th>Company</th><th>Role</th><th>Status</th></tr></thead><tbody>
      {% for a in recent %}<tr><td>{{a.name}}</td><td>{{a.company}}</td><td>{{a.role}}</td><td><span class="pill">{{a.status}}</span></td></tr>{% endfor %}
      </tbody></table></div>{% else %}<p class="muted">No applications yet. Apply for a job from the Jobs page.</p>{% endif %}
    </div>
    """
    return page("Dashboard", content, students=students, jobs=jobs, applications=applications, selected=selected, recent=recent)

@app.route("/students", methods=["GET", "POST"])
def students_page():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()
        skills = request.form.get("skills", "").strip()
        try:
            percentage = float(request.form.get("percentage", "0"))
            if not name or not email or not course or not skills or not 0 <= percentage <= 100:
                raise ValueError
            with get_db() as db:
                db.execute("INSERT INTO students(name,email,course,percentage,skills) VALUES(?,?,?,?,?)",
                           (name,email,course,percentage,skills))
            flash("Student added successfully.")
        except sqlite3.IntegrityError:
            flash("That email address is already registered.")
        except ValueError:
            flash("Please enter valid student details. Percentage must be between 0 and 100.")
        return redirect(url_for("students_page"))
    with get_db() as db:
        rows = db.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    content = """
    <div class="d-flex justify-content-between align-items-center mb-3"><div><h2>Students</h2><p class="muted">Create and manage student profiles.</p></div></div>
    <div class="row g-4"><div class="col-lg-4"><div class="card p-3"><h5>Add Student</h5>
    <form method="post">
    <label class="form-label">Full name</label><input class="form-control mb-2" name="name" required>
    <label class="form-label">Email</label><input class="form-control mb-2" type="email" name="email" required>
    <label class="form-label">Course</label><input class="form-control mb-2" name="course" value="MCA" required>
    <label class="form-label">Percentage</label><input class="form-control mb-2" type="number" min="0" max="100" step="0.01" name="percentage" required>
    <label class="form-label">Skills (comma separated)</label><textarea class="form-control mb-3" name="skills" placeholder="Python, SQL, HTML" required></textarea>
    <button class="btn btn-primary w-100">Save Student</button></form></div></div>
    <div class="col-lg-8"><div class="card p-3"><h5>Student Records</h5><div class="table-responsive"><table class="table align-middle">
    <thead><tr><th>Name</th><th>Course</th><th>Percentage</th><th>Skills</th><th></th></tr></thead><tbody>
    {% for s in rows %}<tr><td><b>{{s.name}}</b><br><small class="muted">{{s.email}}</small></td><td>{{s.course}}</td><td>{{s.percentage}}%</td><td>{{s.skills}}</td>
    <td><form method="post" action="/students/delete/{{s.id}}" onsubmit="return confirm('Delete this student?')"><button class="btn btn-sm btn-outline-danger">Delete</button></form></td></tr>{% endfor %}
    </tbody></table></div></div></div></div>
    """
    return page("Students", content, rows=rows)

@app.post("/students/delete/<int:student_id>")
def delete_student(student_id):
    with get_db() as db:
        db.execute("DELETE FROM students WHERE id=?", (student_id,))
    flash("Student deleted.")
    return redirect(url_for("students_page"))

@app.route("/jobs", methods=["GET", "POST"])
def jobs_page():
    if request.method == "POST":
        company = request.form.get("company", "").strip()
        role = request.form.get("role", "").strip()
        skills = request.form.get("required_skills", "").strip()
        try:
            minimum = float(request.form.get("min_percentage", "0"))
            if not company or not role or not skills or not 0 <= minimum <= 100:
                raise ValueError
            with get_db() as db:
                db.execute("INSERT INTO jobs(company,role,min_percentage,required_skills) VALUES(?,?,?,?)",
                           (company,role,minimum,skills))
            flash("Job opportunity added.")
        except ValueError:
            flash("Enter valid job details and a percentage between 0 and 100.")
        return redirect(url_for("jobs_page"))
    with get_db() as db:
        jobs = db.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
        students = db.execute("SELECT * FROM students ORDER BY name").fetchall()
    content = """
    <h2>Job Opportunities</h2><p class="muted">Add jobs and check student eligibility and skill match.</p>
    <div class="row g-4"><div class="col-lg-4"><div class="card p-3"><h5>Add Job</h5>
    <form method="post"><label class="form-label">Company</label><input class="form-control mb-2" name="company" required>
    <label class="form-label">Job role</label><input class="form-control mb-2" name="role" required>
    <label class="form-label">Minimum percentage</label><input class="form-control mb-2" type="number" min="0" max="100" step=".01" name="min_percentage" required>
    <label class="form-label">Required skills (comma separated)</label><textarea class="form-control mb-3" name="required_skills" required></textarea>
    <button class="btn btn-primary w-100">Add Job</button></form></div></div>
    <div class="col-lg-8">{% for j in jobs %}<div class="card p-3 mb-3">
    <div class="d-flex justify-content-between"><div><h5>{{j.role}}</h5><div class="muted">{{j.company}}</div></div><span class="pill">Minimum {{j.min_percentage}}%</span></div>
    <p class="mt-2 mb-2"><b>Skills:</b> {{j.required_skills}}</p>
    <form method="post" action="/apply/{{j.id}}" class="d-flex gap-2 flex-wrap">
    <select class="form-select" name="student_id" required style="max-width:260px"><option value="">Select student</option>
    {% for s in students %}<option value="{{s.id}}">{{s.name}} ({{s.percentage}}%)</option>{% endfor %}</select>
    <button class="btn btn-primary">Check & Apply</button></form>
    <form method="post" action="/jobs/delete/{{j.id}}" class="mt-2" onsubmit="return confirm('Delete this job?')"><button class="btn btn-sm btn-outline-danger">Delete Job</button></form>
    </div>{% else %}<p>No jobs added yet.</p>{% endfor %}</div></div>
    """
    return page("Jobs", content, jobs=jobs, students=students)

@app.post("/jobs/delete/<int:job_id>")
def delete_job(job_id):
    with get_db() as db:
        db.execute("DELETE FROM jobs WHERE id=?", (job_id,))
    flash("Job deleted.")
    return redirect(url_for("jobs_page"))

@app.post("/apply/<int:job_id>")
def apply_job(job_id):
    student_id = request.form.get("student_id", type=int)
    with get_db() as db:
        student = db.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        job = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        if not student or not job:
            flash("Please select a valid student and job.")
        elif student["percentage"] < job["min_percentage"]:
            flash(f"{student['name']} is not eligible. Required percentage: {job['min_percentage']}%.")
        else:
            try:
                db.execute("INSERT INTO applications(student_id,job_id,status) VALUES(?,?,?)",
                           (student_id,job_id,"Applied"))
                score = match_score(student["skills"], job["required_skills"])
                flash(f"Application submitted! Skill match for {student['name']}: {score}%.")
            except sqlite3.IntegrityError:
                flash("This student has already applied for this job.")
    return redirect(url_for("applications_page"))

@app.route("/applications")
def applications_page():
    with get_db() as db:
        rows = db.execute("""
            SELECT a.id, s.name, s.percentage, j.company, j.role, j.required_skills, s.skills, a.status
            FROM applications a JOIN students s ON s.id=a.student_id
            JOIN jobs j ON j.id=a.job_id ORDER BY a.id DESC
        """).fetchall()
    data = []
    for row in rows:
        item = dict(row)
        item["score"] = match_score(item["skills"], item["required_skills"])
        data.append(item)
    content = """
    <h2>Applications</h2><p class="muted">Review applications and update their status.</p>
    <div class="card p-3"><div class="table-responsive"><table class="table align-middle">
    <thead><tr><th>Student</th><th>Company / Role</th><th>Skill Match</th><th>Status</th><th>Update</th></tr></thead><tbody>
    {% for a in rows %}<tr><td><b>{{a.name}}</b><br><small>{{a.percentage}}%</small></td><td>{{a.company}}<br><small class="muted">{{a.role}}</small></td>
    <td><b>{{a.score}}%</b></td><td><span class="pill">{{a.status}}</span></td><td>
    <form method="post" action="/applications/status/{{a.id}}" class="d-flex gap-2">
    <select class="form-select form-select-sm" name="status"><option {% if a.status=='Applied' %}selected{% endif %}>Applied</option><option {% if a.status=='Selected' %}selected{% endif %}>Selected</option><option {% if a.status=='Rejected' %}selected{% endif %}>Rejected</option></select>
    <button class="btn btn-sm btn-outline-primary">Save</button></form></td></tr>
    {% else %}<tr><td colspan="5" class="text-center muted">No applications yet. Visit Jobs and submit an application.</td></tr>{% endfor %}
    </tbody></table></div></div>
    """
    return page("Applications", content, rows=data)

@app.post("/applications/status/<int:application_id>")
def update_status(application_id):
    status = request.form.get("status")
    if status in ("Applied", "Selected", "Rejected"):
        with get_db() as db:
            db.execute("UPDATE applications SET status=? WHERE id=?", (status, application_id))
        flash("Application status updated.")
    return redirect(url_for("applications_page"))

if __name__ == "__main__":
    init_db()
    print("CampusConnect is starting. Open http://127.0.0.1:5000 in your browser.")
    app.run(debug=True)
