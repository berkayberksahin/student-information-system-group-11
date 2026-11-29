import os
import time
from functools import wraps

import psycopg2
import psycopg2.extras
from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")

DB_CONFIG = dict(
    host=os.environ.get("DB_HOST", "db"),
    port=int(os.environ.get("DB_PORT", "5432")),
    dbname=os.environ.get("DB_NAME", "sis"),
    user=os.environ.get("DB_USER", "sis"),
    password=os.environ.get("DB_PASSWORD", "sis_pass"),
)

GRADES = ["AA", "BA", "BB", "CB", "CC", "DC", "DD", "FD", "FF"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
TITLES = ["Professor", "Associate Professor", "Assistant Professor", "Lecturer"]
def get_db():
    if "db" not in g:
        last = None
        for _ in range(10):
            try:
                g.db = psycopg2.connect(cursor_factory=psycopg2.extras.RealDictCursor,
                                        **DB_CONFIG)
                break
            except psycopg2.OperationalError as exc:
                last = exc
                time.sleep(1)
        else:
            raise last
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=(), one=False):
    cur = get_db().cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description]
    cur.close()
    if one:
        return rows[0] if rows else None
    return rows, cols


def rows_of(sql, params=()):
    return query(sql, params)[0]


def friendly(exc):
    code = getattr(exc, "pgcode", None)
    if code == "23505":
        return "That record already exists (a unique value is duplicated)."
    if code == "23503":
        return "Operation blocked: the record is referenced by other records, or the referenced record does not exist."
    if code == "23514":
        return "A value breaks a rule (for example an end date before the start date, or an invalid range)."
    if code == "23502":
        return "A required field is missing."
    if code and code.startswith("22"):
        return "A value has an invalid format."
    return "Database error: " + str(exc).splitlines()[0]


def run(sql, params=(), ok_message=None):
    db = get_db()
    try:
        with db.cursor() as cur:
            cur.execute(sql, params)
            affected = cur.rowcount
        db.commit()
        if ok_message and affected:
            flash(ok_message, "ok")
        return affected > 0
    except psycopg2.Error as exc:
        db.rollback()
        flash(friendly(exc), "error")
        return False
def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("login"))
            if session["role"] not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@app.errorhandler(403)
def forbidden(_e):
    return render_template("error.html", code=403,
                           message="You do not have permission to view this page."), 403


@app.errorhandler(404)
def not_found(_e):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(400)
def bad_request(_e):
    return render_template("error.html", code=400,
                           message="Invalid request."), 400


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = query("SELECT * FROM user_account WHERE username = %s",
                     (username,), one=True)
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session.update(user_id=user["user_id"], username=user["username"],
                           role=user["role"], student_id=user["student_id"],
                           instructor_id=user["instructor_id"])
            return redirect(url_for("home"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return redirect(url_for({"admin": "admin_home", "instructor": "instructor_home",
                             "student": "student_home"}[session["role"]]))
def F(name, label, ftype="text", **kw):
    return dict(name=name, label=label, type=ftype, **kw)


ENTITIES = {
    "students": dict(
        table="student", pk="student_id", title="Students", single="student",
        fields=[F("student_number", "Student number"), F("first_name", "First name"),
                F("last_name", "Last name"), F("email", "E-mail", "email"),
                F("birth_date", "Birth date", "date"),
                F("enrollment_year", "Enrollment year", "number"),
                F("department_id", "Department", "fk", ref="departments"),
                F("advisor_id", "Advisor", "fk", ref="instructors", optional=True)],
        list_sql="""SELECT s.student_id AS id, s.student_number, s.first_name, s.last_name,
                           s.email, s.enrollment_year, d.name AS department,
                           a.first_name || ' ' || a.last_name AS advisor
                    FROM student s JOIN department d ON d.department_id = s.department_id
                    LEFT JOIN instructor a ON a.instructor_id = s.advisor_id
                    ORDER BY s.student_number""",
        options_sql="""SELECT student_id AS id, student_number || ' - ' || first_name || ' ' || last_name AS label
                       FROM student ORDER BY student_number"""),
    "instructors": dict(
        table="instructor", pk="instructor_id", title="Instructors", single="instructor",
        fields=[F("first_name", "First name"), F("last_name", "Last name"),
                F("email", "E-mail", "email"), F("title", "Title", "select", choices=TITLES),
                F("department_id", "Department", "fk", ref="departments")],
        list_sql="""SELECT i.instructor_id AS id, i.first_name, i.last_name, i.email,
                           i.title, d.name AS department
                    FROM instructor i JOIN department d ON d.department_id = i.department_id
                    ORDER BY i.last_name""",
        options_sql="""SELECT instructor_id AS id, first_name || ' ' || last_name AS label
                       FROM instructor ORDER BY last_name"""),
    "courses": dict(
        table="course", pk="course_id", title="Courses", single="course",
        fields=[F("course_code", "Course code"), F("title", "Title"),
                F("credits", "Credits", "number"),
                F("department_id", "Department", "fk", ref="departments")],
        list_sql="""SELECT c.course_id AS id, c.course_code, c.title, c.credits,
                           d.name AS department
                    FROM course c JOIN department d ON d.department_id = c.department_id
                    ORDER BY c.course_code""",
        options_sql="""SELECT course_id AS id, course_code || ' - ' || title AS label
                       FROM course ORDER BY course_code"""),
    "sections": dict(
        table="section", pk="section_id", title="Sections", single="section",
        fields=[F("course_id", "Course", "fk", ref="courses"),
                F("semester_id", "Semester", "fk", ref="semesters"),
                F("instructor_id", "Instructor", "fk", ref="instructors"),
                F("classroom_id", "Classroom", "fk", ref="classrooms"),
                F("section_no", "Section no", "number"),
                F("day_of_week", "Day", "select", choices=DAYS),
                F("start_time", "Start time", "time"), F("end_time", "End time", "time")],
        list_sql="""SELECT sec.section_id AS id, c.course_code, sec.section_no, sm.name AS semester,
                           i.first_name || ' ' || i.last_name AS instructor,
                           cl.building || ' ' || cl.room_number AS classroom,
                           sec.day_of_week AS day,
                           to_char(sec.start_time, 'HH24:MI') || '-' || to_char(sec.end_time, 'HH24:MI') AS time
                    FROM section sec
                    JOIN course c ON c.course_id = sec.course_id
                    JOIN semester sm ON sm.semester_id = sec.semester_id
                    JOIN instructor i ON i.instructor_id = sec.instructor_id
                    JOIN classroom cl ON cl.classroom_id = sec.classroom_id
                    ORDER BY sm.start_date DESC, c.course_code, sec.section_no""",
        options_sql="""SELECT sec.section_id AS id,
                              c.course_code || ' sec ' || sec.section_no || ' (' || sm.name || ')' AS label
                       FROM section sec JOIN course c ON c.course_id = sec.course_id
                       JOIN semester sm ON sm.semester_id = sec.semester_id
                       ORDER BY sm.start_date DESC, c.course_code, sec.section_no"""),
    "enrollments": dict(
        table="enrollment", pk="enrollment_id", title="Enrollments", single="enrollment",
        fields=[F("student_id", "Student", "fk", ref="students"),
                F("section_id", "Section", "fk", ref="sections"),
                F("grade_letter", "Grade", "select", choices=GRADES, optional=True)],
        list_sql="""SELECT e.enrollment_id AS id, s.student_number,
                           s.first_name || ' ' || s.last_name AS student,
                           c.course_code, sm.name AS semester, e.grade_letter AS grade
                    FROM enrollment e
                    JOIN student s ON s.student_id = e.student_id
                    JOIN section sec ON sec.section_id = e.section_id
                    JOIN course c ON c.course_id = sec.course_id
                    JOIN semester sm ON sm.semester_id = sec.semester_id
                    ORDER BY sm.start_date DESC, c.course_code, s.student_number""",
        options_sql=None),
    "departments": dict(
        table="department", pk="department_id", title="Departments", single="department",
        fields=[F("name", "Name"), F("building", "Building"),
                F("phone", "Phone", optional=True)],
        list_sql="""SELECT department_id AS id, name, building, phone
                    FROM department ORDER BY name""",
        options_sql="SELECT department_id AS id, name AS label FROM department ORDER BY name"),
    "classrooms": dict(
        table="classroom", pk="classroom_id", title="Classrooms", single="classroom",
        fields=[F("building", "Building"), F("room_number", "Room number"),
                F("capacity", "Capacity", "number")],
        list_sql="""SELECT classroom_id AS id, building, room_number, capacity
                    FROM classroom ORDER BY building, room_number""",
        options_sql="""SELECT classroom_id AS id, building || ' ' || room_number || ' (cap. ' || capacity || ')' AS label
                       FROM classroom ORDER BY building, room_number"""),
    "semesters": dict(
        table="semester", pk="semester_id", title="Semesters", single="semester",
        fields=[F("name", "Name"), F("start_date", "Start date", "date"),
                F("end_date", "End date", "date")],
        list_sql="""SELECT semester_id AS id, name, start_date, end_date
                    FROM semester ORDER BY start_date DESC""",
        options_sql="SELECT semester_id AS id, name AS label FROM semester ORDER BY start_date DESC"),
}

ADMIN_MENU = ["students", "instructors", "courses", "sections", "enrollments",
              "departments", "classrooms", "semesters"]


def get_entity(key):
    ent = ENTITIES.get(key)
    if ent is None:
        abort(404)
    return ent


def parse_form(ent):
    values = {}
    for f in ent["fields"]:
        raw = request.form.get(f["name"], "").strip()
        if raw == "":
            if f.get("optional"):
                values[f["name"]] = None
                continue
            raise ValueError(f"{f['label']} is required.")
        if f["type"] in ("number", "fk"):
            try:
                raw = int(raw)
            except ValueError:
                raise ValueError(f"{f['label']} must be a number.")
        values[f["name"]] = raw
    return values


def form_options(ent):
    opts = {}
    for f in ent["fields"]:
        if f["type"] == "fk":
            opts[f["name"]] = rows_of(ENTITIES[f["ref"]]["options_sql"])
    return opts


@app.route("/admin")
@role_required("admin")
def admin_home():
    counts = query("""SELECT (SELECT COUNT(*) FROM student)    AS students,
                             (SELECT COUNT(*) FROM instructor) AS instructors,
                             (SELECT COUNT(*) FROM course)     AS courses,
                             (SELECT COUNT(*) FROM section)    AS sections,
                             (SELECT COUNT(*) FROM enrollment) AS enrollments""", one=True)
    return render_template("admin_home.html", counts=counts)


@app.route("/admin/<key>")
@role_required("admin")
def admin_list(key):
    ent = get_entity(key)
    rows, cols = query(ent["list_sql"])
    return render_template("list.html", ent=ent, key=key, rows=rows,
                           cols=[c for c in cols if c != "id"])


@app.route("/admin/<key>/new", methods=["GET", "POST"])
@role_required("admin")
def admin_new(key):
    ent = get_entity(key)
    if request.method == "POST":
        try:
            values = parse_form(ent)
        except ValueError as exc:
            flash(str(exc), "error")
            return render_template("form.html", ent=ent, key=key, values=request.form,
                                   opts=form_options(ent), editing=False)
        cols = list(values)
        sql = "INSERT INTO {} ({}) VALUES ({})".format(
            ent["table"], ", ".join(cols), ", ".join(["%s"] * len(cols)))
        if run(sql, [values[c] for c in cols], f"New {ent['single']} added."):
            return redirect(url_for("admin_list", key=key))
        return render_template("form.html", ent=ent, key=key, values=request.form,
                               opts=form_options(ent), editing=False)
    return render_template("form.html", ent=ent, key=key, values={},
                           opts=form_options(ent), editing=False)


@app.route("/admin/<key>/<int:item_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def admin_edit(key, item_id):
    ent = get_entity(key)
    current = query(f"SELECT * FROM {ent['table']} WHERE {ent['pk']} = %s",
                    (item_id,), one=True)
    if current is None:
        abort(404)
    if request.method == "POST":
        try:
            values = parse_form(ent)
        except ValueError as exc:
            flash(str(exc), "error")
            return render_template("form.html", ent=ent, key=key, values=request.form,
                                   opts=form_options(ent), editing=True, item_id=item_id)
        cols = list(values)
        sql = "UPDATE {} SET {} WHERE {} = %s".format(
            ent["table"], ", ".join(f"{c} = %s" for c in cols), ent["pk"])
        if run(sql, [values[c] for c in cols] + [item_id], f"{ent['single'].capitalize()} updated."):
            return redirect(url_for("admin_list", key=key))
        return render_template("form.html", ent=ent, key=key, values=request.form,
                               opts=form_options(ent), editing=True, item_id=item_id)
    values = {k: ("" if v is None else str(v)) for k, v in current.items()}
    return render_template("form.html", ent=ent, key=key, values=values,
                           opts=form_options(ent), editing=True, item_id=item_id)


@app.route("/admin/<key>/<int:item_id>/delete", methods=["POST"])
@role_required("admin")
def admin_delete(key, item_id):
    ent = get_entity(key)
    run(f"DELETE FROM {ent['table']} WHERE {ent['pk']} = %s", (item_id,),
        f"{ent['single'].capitalize()} deleted.")
    return redirect(url_for("admin_list", key=key))


REPORTS = [
    ("Current semester timetable (JOIN)",
     "Which student takes which course this semester, with whom and where.",
     """SELECT s.student_number,
       s.first_name || ' ' || s.last_name AS student,
       c.course_code, c.title,
       i.first_name || ' ' || i.last_name AS instructor,
       cl.building || ' ' || cl.room_number AS classroom,
       sec.day_of_week, sec.start_time
FROM enrollment e
JOIN student    s   ON s.student_id    = e.student_id
JOIN section    sec ON sec.section_id  = e.section_id
JOIN course     c   ON c.course_id     = sec.course_id
JOIN semester   sm  ON sm.semester_id  = sec.semester_id
JOIN instructor i   ON i.instructor_id = sec.instructor_id
JOIN classroom  cl  ON cl.classroom_id = sec.classroom_id
WHERE sm.start_date = (SELECT MAX(start_date) FROM semester)
ORDER BY c.course_code, s.last_name"""),
    ("Average grade point per department (GROUP BY + ORDER BY)",
     "Graded enrollments only, 4.0 scale.",
     """SELECT d.name AS department,
       COUNT(DISTINCT s.student_id) AS students_with_grades,
       COUNT(e.enrollment_id)       AS graded_enrollments,
       ROUND(AVG(grade_point(e.grade_letter)), 2) AS avg_grade_point
FROM department d
JOIN student    s ON s.department_id = d.department_id
JOIN enrollment e ON e.student_id    = s.student_id
WHERE e.grade_letter IS NOT NULL
GROUP BY d.name
ORDER BY avg_grade_point DESC"""),
    ("Students above the overall average (SUBQUERY)",
     "Students whose average grade point is higher than the average of all grades.",
     """SELECT s.student_number,
       s.first_name || ' ' || s.last_name AS student,
       ROUND(AVG(grade_point(e.grade_letter)), 2) AS avg_grade_point
FROM student s
JOIN enrollment e ON e.student_id = s.student_id
WHERE e.grade_letter IS NOT NULL
GROUP BY s.student_id, s.student_number, s.first_name, s.last_name
HAVING AVG(grade_point(e.grade_letter)) > (SELECT AVG(grade_point(grade_letter))
                                           FROM enrollment
                                           WHERE grade_letter IS NOT NULL)
ORDER BY avg_grade_point DESC"""),
]


@app.route("/admin/reports")
@role_required("admin")
def admin_reports():
    results = []
    for title, description, sql in REPORTS:
        rows, cols = query(sql)
        results.append(dict(title=title, description=description, sql=sql,
                            rows=rows, cols=cols))
    return render_template("reports.html", results=results)
@app.route("/instructor")
@role_required("instructor")
def instructor_home():
    me = query("""SELECT i.*, d.name AS department FROM instructor i
                  JOIN department d ON d.department_id = i.department_id
                  WHERE i.instructor_id = %s""", (session["instructor_id"],), one=True)
    sections = rows_of("""
        SELECT sec.section_id, c.course_code, c.title, sec.section_no, sm.name AS semester,
               sec.day_of_week, to_char(sec.start_time, 'HH24:MI') AS start_time,
               cl.building || ' ' || cl.room_number AS classroom,
               (SELECT COUNT(*) FROM enrollment e WHERE e.section_id = sec.section_id) AS students
        FROM section sec
        JOIN course c ON c.course_id = sec.course_id
        JOIN semester sm ON sm.semester_id = sec.semester_id
        JOIN classroom cl ON cl.classroom_id = sec.classroom_id
        WHERE sec.instructor_id = %s
        ORDER BY sm.start_date DESC, c.course_code""", (session["instructor_id"],))
    return render_template("instructor_home.html", me=me, sections=sections)


def own_section_or_404(section_id):
    sec = query("""SELECT sec.section_id, c.course_code, c.title, sec.section_no, sm.name AS semester
                   FROM section sec JOIN course c ON c.course_id = sec.course_id
                   JOIN semester sm ON sm.semester_id = sec.semester_id
                   WHERE sec.section_id = %s AND sec.instructor_id = %s""",
                (section_id, session["instructor_id"]), one=True)
    if sec is None:
        abort(404)
    return sec


@app.route("/instructor/section/<int:section_id>")
@role_required("instructor")
def instructor_section(section_id):
    sec = own_section_or_404(section_id)
    roster = rows_of("""SELECT e.enrollment_id, s.student_number, s.first_name, s.last_name,
                               e.grade_letter
                        FROM enrollment e JOIN student s ON s.student_id = e.student_id
                        WHERE e.section_id = %s ORDER BY s.last_name""", (section_id,))
    return render_template("instructor_section.html", sec=sec, roster=roster, grades=GRADES)


@app.route("/instructor/grade/<int:enrollment_id>", methods=["POST"])
@role_required("instructor")
def instructor_grade(enrollment_id):
    owner = query("""SELECT sec.section_id FROM enrollment e
                     JOIN section sec ON sec.section_id = e.section_id
                     WHERE e.enrollment_id = %s AND sec.instructor_id = %s""",
                  (enrollment_id, session["instructor_id"]), one=True)
    if owner is None:
        abort(403)
    grade = request.form.get("grade_letter", "") or None
    if grade is not None and grade not in GRADES:
        abort(400)
    run("UPDATE enrollment SET grade_letter = %s WHERE enrollment_id = %s",
        (grade, enrollment_id), "Grade saved.")
    return redirect(url_for("instructor_section", section_id=owner["section_id"]))
@app.route("/student")
@role_required("student")
def student_home():
    me = query("""SELECT s.*, d.name AS department,
                         a.first_name || ' ' || a.last_name AS advisor
                  FROM student s JOIN department d ON d.department_id = s.department_id
                  LEFT JOIN instructor a ON a.instructor_id = s.advisor_id
                  WHERE s.student_id = %s""", (session["student_id"],), one=True)
    courses = rows_of("""
        SELECT e.enrollment_id, c.course_code, c.title, c.credits, sm.name AS semester,
               i.first_name || ' ' || i.last_name AS instructor, e.grade_letter
        FROM enrollment e
        JOIN section sec ON sec.section_id = e.section_id
        JOIN course c ON c.course_id = sec.course_id
        JOIN semester sm ON sm.semester_id = sec.semester_id
        JOIN instructor i ON i.instructor_id = sec.instructor_id
        WHERE e.student_id = %s
        ORDER BY sm.start_date DESC, c.course_code""", (session["student_id"],))
    gpa = query("""SELECT ROUND(SUM(grade_point(e.grade_letter) * c.credits) / SUM(c.credits), 2) AS gpa
                   FROM enrollment e JOIN section sec ON sec.section_id = e.section_id
                   JOIN course c ON c.course_id = sec.course_id
                   WHERE e.student_id = %s AND e.grade_letter IS NOT NULL""",
                (session["student_id"],), one=True)["gpa"]
    return render_template("student_home.html", me=me, courses=courses, gpa=gpa)


@app.route("/student/profile", methods=["POST"])
@role_required("student")
def student_profile():
    email = request.form.get("email", "").strip()
    if "@" not in email:
        flash("Please enter a valid e-mail address.", "error")
    else:
        run("UPDATE student SET email = %s WHERE student_id = %s",
            (email, session["student_id"]), "E-mail updated.")
    return redirect(url_for("student_home"))


@app.route("/student/register")
@role_required("student")
def student_register():
    semester = query("SELECT * FROM semester ORDER BY start_date DESC LIMIT 1", one=True)
    sections = rows_of("""
        SELECT sec.section_id, c.course_code, c.title, c.credits, sec.section_no,
               i.first_name || ' ' || i.last_name AS instructor, sec.day_of_week,
               to_char(sec.start_time, 'HH24:MI') || '-' || to_char(sec.end_time, 'HH24:MI') AS time,
               cl.capacity,
               (SELECT COUNT(*) FROM enrollment e WHERE e.section_id = sec.section_id) AS enrolled,
               (SELECT e.enrollment_id FROM enrollment e
                 WHERE e.section_id = sec.section_id AND e.student_id = %s) AS my_enrollment
        FROM section sec
        JOIN course c ON c.course_id = sec.course_id
        JOIN instructor i ON i.instructor_id = sec.instructor_id
        JOIN classroom cl ON cl.classroom_id = sec.classroom_id
        WHERE sec.semester_id = %s
        ORDER BY c.course_code, sec.section_no""", (session["student_id"], semester["semester_id"]))
    return render_template("student_register.html", semester=semester, sections=sections)


@app.route("/student/enroll/<int:section_id>", methods=["POST"])
@role_required("student")
def student_enroll(section_id):
    latest = query("SELECT semester_id FROM semester ORDER BY start_date DESC LIMIT 1", one=True)
    sec = query("""SELECT sec.section_id, cl.capacity,
                          (SELECT COUNT(*) FROM enrollment e WHERE e.section_id = sec.section_id) AS enrolled
                   FROM section sec JOIN classroom cl ON cl.classroom_id = sec.classroom_id
                   WHERE sec.section_id = %s AND sec.semester_id = %s""",
                (section_id, latest["semester_id"]), one=True)
    if sec is None:
        abort(404)
    if sec["enrolled"] >= sec["capacity"]:
        flash("This section is full.", "error")
    else:
        run("INSERT INTO enrollment (student_id, section_id) VALUES (%s, %s)",
            (session["student_id"], section_id), "You are enrolled in the section.")
    return redirect(url_for("student_register"))


@app.route("/student/drop/<int:enrollment_id>", methods=["POST"])
@role_required("student")
def student_drop(enrollment_id):
    if not run("""DELETE FROM enrollment
                  WHERE enrollment_id = %s AND student_id = %s AND grade_letter IS NULL""",
               (enrollment_id, session["student_id"]), "Section dropped."):
        flash("This enrollment cannot be dropped.", "error")
    return redirect(url_for("student_register"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
