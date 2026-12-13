"""Module 5 (Model): grades, letter grades and GPA.

Design pattern: Strategy - the grading scale can be replaced without touching GradeModel.
"""
from .db import get_db


class GradingStrategy:
    def letter(self, total):
        raise NotImplementedError

    def points(self, total):
        raise NotImplementedError


class StandardScale(GradingStrategy):
    SCALE = [(90, "A", 4.0), (85, "A-", 3.7), (80, "B+", 3.3), (75, "B", 3.0),
             (70, "B-", 2.7), (65, "C+", 2.3), (60, "C", 2.0), (50, "D", 1.0), (0, "F", 0.0)]

    def _row(self, total):
        for low, letter, pts in self.SCALE:
            if total >= low:
                return letter, pts
        return "F", 0.0

    def letter(self, total):
        return self._row(total)[0]

    def points(self, total):
        return self._row(total)[1]


class GradeModel:
    strategy = StandardScale()
    LIMITS = {"coursework": 20, "midterm": 30, "final_exam": 50}

    @staticmethod
    def get(enrollment_id):
        return get_db().execute("SELECT * FROM grades WHERE enrollment_id = ?", (enrollment_id,)).fetchone()

    @staticmethod
    def save(enrollment_id, coursework, midterm, final_exam):
        values = {}
        for name, raw in (("coursework", coursework), ("midterm", midterm), ("final_exam", final_exam)):
            try:
                v = float(raw)
            except (TypeError, ValueError):
                raise ValueError(f"{name.replace('_', ' ').title()} must be a number.")
            if not 0 <= v <= GradeModel.LIMITS[name]:
                raise ValueError(f"{name.replace('_', ' ').title()} must be between 0 and {GradeModel.LIMITS[name]}.")
            values[name] = v
        db = get_db()
        db.execute(
            """INSERT INTO grades (enrollment_id, coursework, midterm, final_exam) VALUES (?,?,?,?)
               ON CONFLICT(enrollment_id) DO UPDATE SET coursework=excluded.coursework,
               midterm=excluded.midterm, final_exam=excluded.final_exam""",
            (enrollment_id, values["coursework"], values["midterm"], values["final_exam"]),
        )
        db.commit()

    @staticmethod
    def total(row):
        return round(row["coursework"] + row["midterm"] + row["final_exam"], 2)

    @staticmethod
    def for_course(course_id):
        rows = get_db().execute(
            """SELECT e.id AS enrollment_id, s.student_code, u.full_name,
                      g.coursework, g.midterm, g.final_exam
               FROM enrollments e JOIN students s ON s.id = e.student_id
               JOIN users u ON u.id = s.user_id JOIN grades g ON g.enrollment_id = e.id
               WHERE e.course_id = ? ORDER BY u.full_name""",
            (course_id,),
        ).fetchall()
        return [GradeModel._decorate(r) for r in rows]

    @staticmethod
    def transcript(student_id):
        rows = get_db().execute(
            """SELECT c.code, c.title, c.credits, c.semester, g.coursework, g.midterm, g.final_exam
               FROM enrollments e JOIN courses c ON c.id = e.course_id
               JOIN grades g ON g.enrollment_id = e.id
               WHERE e.student_id = ? ORDER BY c.semester, c.code""",
            (student_id,),
        ).fetchall()
        return [GradeModel._decorate(r) for r in rows]

    @staticmethod
    def _decorate(row):
        d = dict(row)
        d["total"] = GradeModel.total(row)
        d["letter"] = GradeModel.strategy.letter(d["total"])
        d["points"] = GradeModel.strategy.points(d["total"])
        return d

    @staticmethod
    def gpa(student_id):
        """Credit-weighted GPA over graded courses (final exam entered)."""
        rows = [r for r in GradeModel.transcript(student_id) if r["final_exam"] > 0]
        credits = sum(r["credits"] for r in rows)
        if not credits:
            return 0.0
        return round(sum(r["points"] * r["credits"] for r in rows) / credits, 2)
