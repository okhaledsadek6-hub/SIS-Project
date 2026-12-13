"""Demo data."""
from datetime import date, timedelta

from .models.attendance_model import AttendanceModel
from .models.course_model import CourseModel
from .models.enrollment_model import EnrollmentModel
from .models.grade_model import GradeModel
from .models.student_model import StudentModel
from .models.user_model import UserModel


def seed():
    UserModel.create("admin", "admin123", "admin", "System Administrator", "admin@ecu.edu.eg")
    i1 = UserModel.create("dr.heba", "teach123", "instructor", "Dr. Heba Hamdy", "heba@ecu.edu.eg")
    i2 = UserModel.create("dr.omar", "teach123", "instructor", "Dr. Omar Khaled", "omar@ecu.edu.eg")

    courses = [
        ("CSC3201", "Software Engineering", 3, 30, "Fall-2025", i1),
        ("CSC2101", "Data Structures", 3, 30, "Fall-2025", i2),
        ("CSC2205", "Database Systems", 3, 25, "Fall-2025", i1),
        ("MTH1101", "Calculus I", 3, 40, "Fall-2025", i2),
        ("CSC3310", "Operating Systems", 3, 2, "Fall-2025", i2),
        ("ENG1001", "Technical English", 2, 40, "Fall-2025", i1),
    ]
    cids = [CourseModel.create(*c[:5], instructor_id=c[5]) for c in courses]

    students = [
        ("ahmed", "Ahmed Mostafa", "ahmed@student.ecu.edu.eg", "Computer Science", 3),
        ("sara", "Sara Mahmoud", "sara@student.ecu.edu.eg", "Computer Science", 3),
        ("youssef", "Youssef Adel", "youssef@student.ecu.edu.eg", "Information Systems", 2),
        ("mariam", "Mariam Hassan", "mariam@student.ecu.edu.eg", "Computer Science", 3),
    ]
    sids = [StudentModel.create(u, "student123", n, e, d, lv, "01000000000", "2004-05-01")
            for u, n, e, d, lv in students]

    marks = {0: (18, 25, 42), 1: (19, 28, 47), 2: (14, 20, 30), 3: (16, 22, 38)}
    today = date.today()
    for idx, sid in enumerate(sids):
        for cid in cids[:3]:
            eid = EnrollmentModel.enroll(sid, cid)
            GradeModel.save(eid, *marks[idx])
            for week in range(1, 4):
                status = "absent" if (idx + week) % 5 == 0 else "present"
                AttendanceModel.mark(eid, (today - timedelta(days=7 * week)).isoformat(), status)
