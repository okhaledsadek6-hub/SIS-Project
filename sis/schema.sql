PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS grades;
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('admin', 'instructor', 'student')),
    full_name     TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE
);

CREATE TABLE students (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    student_code TEXT NOT NULL UNIQUE,
    department   TEXT NOT NULL,
    level        INTEGER NOT NULL CHECK (level BETWEEN 1 AND 5),
    phone        TEXT,
    birth_date   TEXT
);

CREATE TABLE courses (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    code          TEXT NOT NULL UNIQUE,
    title         TEXT NOT NULL,
    credits       INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 6),
    capacity      INTEGER NOT NULL CHECK (capacity > 0),
    semester      TEXT NOT NULL,
    instructor_id INTEGER REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE enrollments (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    course_id   INTEGER NOT NULL REFERENCES courses(id)  ON DELETE CASCADE,
    enrolled_on TEXT NOT NULL DEFAULT (date('now')),
    UNIQUE (student_id, course_id)
);

CREATE TABLE grades (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    enrollment_id INTEGER NOT NULL UNIQUE REFERENCES enrollments(id) ON DELETE CASCADE,
    coursework    REAL NOT NULL DEFAULT 0 CHECK (coursework BETWEEN 0 AND 20),
    midterm       REAL NOT NULL DEFAULT 0 CHECK (midterm   BETWEEN 0 AND 30),
    final_exam    REAL NOT NULL DEFAULT 0 CHECK (final_exam BETWEEN 0 AND 50)
);

CREATE TABLE attendance (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    enrollment_id INTEGER NOT NULL REFERENCES enrollments(id) ON DELETE CASCADE,
    session_date  TEXT NOT NULL,
    status        TEXT NOT NULL CHECK (status IN ('present', 'absent', 'late', 'excused')),
    UNIQUE (enrollment_id, session_date)
);
