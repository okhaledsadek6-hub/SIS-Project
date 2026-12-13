"""Automated tests. Test IDs (TC-xx) match the manual test-case table in docs/."""
from datetime import date, timedelta

from sis.models.attendance_model import AttendanceModel
from sis.models.course_model import CourseModel
from sis.models.db import get_db
from sis.models.enrollment_model import EnrollmentModel
from sis.models.grade_model import GradeModel
from sis.models.student_model import StudentModel
from sis.models.user_model import UserModel
import pytest
from conftest import login


# ---------------- Module 1: Authentication & authorisation ----------------
def test_tc01_login_valid(client):
    r = login(client, "admin", "admin123")
    assert b"Welcome, System Administrator" in r.data


def test_tc02_login_invalid(client):
    r = login(client, "admin", "wrong")
    assert b"Invalid username or password" in r.data


def test_tc03_protected_page_requires_login(client):
    r = client.get("/students/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_tc04_student_cannot_open_admin_pages(student):
    assert student.get("/students/").status_code == 403
    assert student.get("/courses/new").status_code == 403


def test_tc05_logout(admin):
    admin.post("/logout")
    assert admin.get("/").status_code == 302


def test_tc06_change_password(student):
    r = student.post("/password", data={"old": "student123", "new": "newpass1"}, follow_redirects=True)
    assert b"Password changed" in r.data
    r = student.post("/password", data={"old": "bad", "new": "newpass1"})
    assert b"incorrect" in r.data


# ---------------- Module 2: Student management ----------------
def test_tc07_create_student(admin):
    r = admin.post("/students/new", data={"username": "newst", "password": "secret1", "full_name": "New Student",
                                          "email": "new@x.com", "department": "CS", "level": "1"}, follow_redirects=True)
    assert b"Student created" in r.data and b"New Student" in r.data


@pytest.mark.parametrize("field,value,msg", [("level", "9", b"Level must be between"),
                                             ("email", "not-an-email", b"Email address is not valid"),
                                             ("password", "123", b"at least 6")])
def test_tc08_create_student_validation(admin, field, value, msg):
    data = {"username": "v1", "password": "secret1", "full_name": "V", "email": "v@x.com", "department": "CS", "level": "1"}
    data[field] = value
    assert msg in admin.post("/students/new", data=data).data


def test_tc09_duplicate_username(admin):
    data = {"username": "ahmed", "password": "secret1", "full_name": "Dup", "email": "dup@x.com", "department": "CS", "level": "1"}
    assert b"already exists" in admin.post("/students/new", data=data).data


def test_tc10_edit_and_search_student(admin):
    r = admin.get("/students/?q=Sara")
    assert b"Sara Mahmoud" in r.data and b"Ahmed Mostafa" not in r.data


def test_tc11_edit_student(admin, app):
    with app.app_context():
        sid = StudentModel.list("Sara")[0]["id"]
    r = admin.post(f"/students/{sid}/edit", data={"full_name": "Sara M. Updated", "email": "sara@student.ecu.edu.eg",
                                                  "department": "Computer Science", "level": "4"}, follow_redirects=True)
    assert b"Student updated" in r.data and b"Sara M. Updated" in r.data


def test_tc12_delete_student(admin, app):
    with app.app_context():
        sid = StudentModel.list("Youssef")[0]["id"]
    r = admin.post(f"/students/{sid}/delete", follow_redirects=True)
    assert b"Student deleted" in r.data and b"Youssef Adel" not in r.data


def test_tc13_student_cannot_view_other_profile(student, app):
    with app.app_context():
        other = StudentModel.list("Sara")[0]["id"]
    assert student.get(f"/students/{other}").status_code == 403


# ---------------- Module 3: Course management ----------------
def test_tc14_create_course(admin):
    r = admin.post("/courses/new", data={"code": "csc4000", "title": "AI", "credits": "3", "capacity": "20",
                                         "semester": "Fall-2025"}, follow_redirects=True)
    assert b"Course created" in r.data and b"CSC4000" in r.data


def test_tc15_duplicate_course_code(admin):
    r = admin.post("/courses/new", data={"code": "CSC3201", "title": "X", "credits": "3", "capacity": "20", "semester": "F"})
    assert b"already exists" in r.data


def test_tc16_course_validation(admin):
    r = admin.post("/courses/new", data={"code": "Z1", "title": "Z", "credits": "9", "capacity": "20", "semester": "F"})
    assert b"Credits must be between" in r.data
    r = admin.post("/courses/new", data={"code": "Z1", "title": "Z", "credits": "3", "capacity": "0", "semester": "F"})
    assert b"Capacity must be at least 1" in r.data


def test_tc17_edit_course_capacity_below_enrolled(admin, app):
    with app.app_context():
        c = CourseModel.list("CSC3201")[0]
    r = admin.post(f"/courses/{c['id']}/edit", data={"code": "CSC3201", "title": "SE", "credits": "3", "capacity": "2",
                                                    "semester": "Fall-2025", "instructor_id": c["instructor_id"]})
    assert b"Capacity cannot be lower" in r.data


def test_tc18_delete_course(admin, app):
    with app.app_context():
        cid = CourseModel.list("ENG1001")[0]["id"]
    r = admin.post(f"/courses/{cid}/delete", follow_redirects=True)
    assert b"Course deleted" in r.data and b"ENG1001" not in r.data


def test_tc19_instructor_sees_only_own_courses(instructor):
    r = instructor.get("/courses/")
    assert b"CSC3201" in r.data and b"CSC2101" not in r.data


# ---------------- Module 4: Registration ----------------
def test_tc20_student_registers(student):
    r = student.post("/enrollment/register", data={"course_id": 4}, follow_redirects=True)
    assert b"Registered successfully" in r.data


def test_tc21_duplicate_registration(student):
    r = student.post("/enrollment/register", data={"course_id": 1}, follow_redirects=True)
    assert b"already enrolled" in r.data


def test_tc22_course_full(app):
    with app.app_context():
        cid = CourseModel.list("CSC3310")[0]["id"]
        ids = [s["id"] for s in StudentModel.list()]
        EnrollmentModel.enroll(ids[0], cid)
        EnrollmentModel.enroll(ids[1], cid)
        with pytest.raises(ValueError, match="full"):
            EnrollmentModel.enroll(ids[2], cid)


def test_tc23_credit_limit(app):
    with app.app_context():
        sid = StudentModel.list("Ahmed")[0]["id"]  # already 9 credits
        for i in range(3):
            CourseModel.create(f"X{i}", "Extra", 3, 10, "Fall-2025")
        extra = [c["id"] for c in CourseModel.list("X")]
        EnrollmentModel.enroll(sid, extra[0])
        EnrollmentModel.enroll(sid, extra[1])
        assert EnrollmentModel.total_credits(sid) == 15
        EnrollmentModel.enroll(sid, extra[2])  # 18, allowed
        with pytest.raises(ValueError, match="Credit limit"):
            EnrollmentModel.enroll(sid, 4)


def test_tc24_drop_course(student):
    r = student.post("/enrollment/drop", data={"course_id": 1}, follow_redirects=True)
    assert b"Course dropped" in r.data


def test_tc25_admin_registers_student(admin, app):
    with app.app_context():
        sid = StudentModel.list("Mariam")[0]["id"]
    r = admin.post("/enrollment/register", data={"student_id": sid, "course_id": 4}, follow_redirects=True)
    assert b"Registered successfully" in r.data


# ---------------- Module 5: Grades ----------------
def test_tc26_instructor_saves_grades(instructor, app):
    with app.app_context():
        rows = GradeModel.for_course(1)
    eid = rows[0]["enrollment_id"]
    data = {f"cw_{r['enrollment_id']}": 10 for r in rows}
    data.update({f"mid_{r['enrollment_id']}": 20 for r in rows})
    data.update({f"fin_{r['enrollment_id']}": 40 for r in rows})
    r = instructor.post("/grades/course/1", data=data, follow_redirects=True)
    assert b"Grades saved" in r.data
    with app.app_context():
        assert GradeModel.total(GradeModel.get(eid)) == 70


def test_tc27_grade_out_of_range(app):
    with app.app_context():
        with pytest.raises(ValueError, match="between 0 and 20"):
            GradeModel.save(1, 25, 10, 10)
        with pytest.raises(ValueError, match="must be a number"):
            GradeModel.save(1, "abc", 10, 10)


@pytest.mark.parametrize("total,letter,points", [(95, "A", 4.0), (82, "B+", 3.3), (60, "C", 2.0), (49.5, "F", 0.0)])
def test_tc28_letter_grade_scale(total, letter, points):
    assert GradeModel.strategy.letter(total) == letter
    assert GradeModel.strategy.points(total) == points


def test_tc29_gpa_is_credit_weighted(app):
    with app.app_context():
        sid = StudentModel.list("Ahmed")[0]["id"]
        # seed: 18+25+42 = 85 -> A- (3.7) in all three 3-credit courses
        assert GradeModel.gpa(sid) == 3.7


def test_tc30_instructor_cannot_grade_other_course(instructor):
    assert instructor.get("/grades/course/2").status_code == 403  # CSC2101 belongs to Dr. Omar


def test_tc31_student_sees_own_transcript(student):
    r = student.get("/grades/transcript")
    assert b"Transcript" in r.data and b"3.70" in r.data
    assert student.get("/grades/course/1").status_code == 403


# ---------------- Module 6: Attendance ----------------
def test_tc32_mark_attendance(instructor, app):
    with app.app_context():
        rows = AttendanceModel.for_course_date(1, date.today().isoformat())
    data = {"session_date": date.today().isoformat()}
    data.update({f"status_{r['enrollment_id']}": "present" for r in rows})
    r = instructor.post("/attendance/course/1", data=data, follow_redirects=True)
    assert b"Attendance saved" in r.data


def test_tc33_future_date_rejected(app):
    with app.app_context():
        with pytest.raises(ValueError, match="future"):
            AttendanceModel.mark(1, (date.today() + timedelta(days=3)).isoformat(), "present")
        with pytest.raises(ValueError, match="YYYY-MM-DD"):
            AttendanceModel.mark(1, "31/12/2025", "present")


def test_tc34_attendance_percentage(app):
    with app.app_context():
        sid = StudentModel.list("Ahmed")[0]["id"]
        rows = AttendanceModel.summary_for_student(sid)
        assert all(r["sessions"] == 3 for r in rows)
        assert all(0 <= r["percentage"] <= 100 for r in rows)


def test_tc35_marking_twice_updates_not_duplicates(app):
    with app.app_context():
        d = date.today().isoformat()
        AttendanceModel.mark(1, d, "absent")
        AttendanceModel.mark(1, d, "late")
        n = get_db().execute("SELECT COUNT(*) FROM attendance WHERE enrollment_id=1 AND session_date=?", (d,)).fetchone()[0]
        assert n == 1


def test_tc36_student_attendance_page(student):
    assert b"Attendance" in student.get("/attendance/me").data


# ---------------- Dashboard / security ----------------
@pytest.mark.parametrize("who", ["admin", "instructor", "student"])
def test_tc37_dashboards(request, who):
    c = request.getfixturevalue(who)
    assert c.get("/").status_code == 200


def test_tc38_csrf_enforced():
    from sis import create_app
    import tempfile, os
    fd, path = tempfile.mkstemp()
    app = create_app({"DATABASE": path, "TESTING": True})
    with app.app_context():
        from sis.models import db
        db.init_db()
        from sis.seed import seed
        seed()
    r = app.test_client().post("/login", data={"username": "admin", "password": "admin123"})
    assert r.status_code == 400
    os.close(fd); os.unlink(path)


def test_tc39_passwords_are_hashed(app):
    with app.app_context():
        assert UserModel.get_by_username("admin")["password_hash"] != "admin123"


def test_tc40_edit_forms_prefill(admin):
    r = admin.get("/students/1/edit")
    assert r.status_code == 200 and b"Ahmed Mostafa" in r.data
    r = admin.get("/courses/1/edit")
    assert r.status_code == 200 and b"CSC3201" in r.data
