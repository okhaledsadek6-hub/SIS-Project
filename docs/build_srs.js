const fs = require("fs");
const D = require("docx");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, HeadingLevel, AlignmentType,
  WidthType, ShadingType, BorderStyle, LevelFormat, PageBreak, TableOfContents, Footer, PageNumber } = D;

const sizes = JSON.parse(fs.readFileSync("/tmp/sizes.json"));
const W = 9026; // text width A4 with 1" margins
const border = { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB" };
const borders = { top: border, bottom: border, left: border, right: border };

const p = (text, opts = {}) => new Paragraph({ spacing: { after: 120 }, ...opts, children: [new TextRun({ text, ...(opts.run || {}) })] });
const h1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const h2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const h3 = t => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const bullet = t => new Paragraph({ numbering: { reference: "b", level: 0 }, spacing: { after: 60 }, children: [new TextRun(t)] });
const caption = t => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: t, italics: true, size: 20, color: "555555" })] });

function img(name, cap, maxW = 6.2, maxH = 8.2) {
  const [w, h] = sizes[name];
  const s = Math.min(maxW * 96 / w, maxH * 96 / h);
  return [new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
    children: [new ImageRun({ type: "png", data: fs.readFileSync(`diagrams/${name}.png`), transformation: { width: Math.round(w * s), height: Math.round(h * s) },
      altText: { title: cap, description: cap, name } })] }), caption(cap)];
}

function table(headers, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const cell = (t, i, head) => new TableCell({ borders, width: { size: widths[i], type: WidthType.DXA },
    shading: head ? { fill: "0D6EFD", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: String(t).split("\n").map(line => new Paragraph({ children: [new TextRun({ text: line, size: 19, bold: head, color: head ? "FFFFFF" : undefined })] })) });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: headers.map((t, i) => cell(t, i, true)) }),
      ...rows.map(r => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false)) }))] });
}
const gap = () => p("");

// ---------- content ----------
const FR = [
  ["FR-01", "Authentication", "The system shall let a user log in with a username and password and shall create a session for the user's role (admin, instructor, student).", "High"],
  ["FR-02", "Authentication", "The system shall reject invalid credentials with a clear message and shall store only salted password hashes.", "High"],
  ["FR-03", "Authentication", "The system shall let a logged-in user log out and change their own password (current password required, minimum 6 characters).", "Medium"],
  ["FR-04", "Authorisation", "The system shall restrict every page to the roles allowed to use it and return a 403 page otherwise; anonymous users are redirected to the login page.", "High"],
  ["FR-05", "Students", "The admin shall add a student (username, password, name, email, department, level 1-5, phone, birth date); a unique student ID is generated automatically.", "High"],
  ["FR-06", "Students", "The admin shall edit, delete, view and search students by name, ID or department.", "High"],
  ["FR-07", "Students", "The system shall validate student data (valid email, level 1-5, numeric phone, unique username/email).", "High"],
  ["FR-08", "Students", "A student shall view only their own profile.", "Medium"],
  ["FR-09", "Courses", "The admin shall create, edit, delete and search courses (code, title, credits 1-6, capacity, semester, instructor).", "High"],
  ["FR-10", "Courses", "The system shall reject duplicate course codes and shall not allow capacity to be set below the current enrolment.", "High"],
  ["FR-11", "Courses", "Instructors shall see only the courses assigned to them; admin and instructor can view a course roster.", "Medium"],
  ["FR-12", "Registration", "A student shall register in and drop courses; the admin can do so on behalf of a student.", "High"],
  ["FR-13", "Registration", "The system shall refuse a registration when the student is already enrolled, the course is full, or total credits would exceed 18.", "High"],
  ["FR-14", "Grades", "An instructor shall enter coursework (0-20), midterm (0-30) and final exam (0-50) marks for students of their own courses.", "High"],
  ["FR-15", "Grades", "The system shall compute the total, the letter grade and grade points using a replaceable grading scale.", "High"],
  ["FR-16", "Grades", "The system shall calculate each student's credit-weighted GPA and show a transcript to the student and the admin.", "High"],
  ["FR-17", "Attendance", "An instructor shall record present / absent / late / excused for each enrolled student for a session date; recording again for the same date updates the record.", "High"],
  ["FR-18", "Attendance", "The system shall reject future or malformed dates.", "Medium"],
  ["FR-19", "Attendance", "A student shall view an attendance summary per course with an attendance percentage.", "Medium"],
  ["FR-20", "Dashboard", "The system shall show a role-specific dashboard (admin statistics, instructor courses, student credits/GPA).", "Medium"],
];
const NFR = [
  ["NFR-01", "Security", "Passwords are hashed (scrypt via Werkzeug); all POST forms carry a CSRF token; SQL uses parameterised queries; role checks run on the server."],
  ["NFR-02", "Usability", "Responsive Bootstrap 5 interface that works on desktop and mobile; every form shows clear validation messages."],
  ["NFR-03", "Performance", "Any page loads in under 2 seconds with up to 5,000 students and 500 courses on a standard PC."],
  ["NFR-04", "Reliability", "Multi-table writes (create student, enrol, save grades) run inside a transaction and roll back on error."],
  ["NFR-05", "Maintainability", "MVC separation: one model, controller and view set per module; business rules live only in models."],
  ["NFR-06", "Portability", "Runs on Windows, Linux and macOS with Python 3.10+ and no external database server."],
  ["NFR-07", "Data integrity", "Foreign keys, UNIQUE and CHECK constraints in the database enforce the same rules as the application."],
  ["NFR-08", "Testability", "Automated pytest suite covering every module (47 tests) plus a manual test-case table."],
];

const UC = [
  ["UC1 Login / Logout", "User (Admin, Instructor, Student)", "User has an account.", "1. User opens the login page.\n2. User enters username and password.\n3. System authenticates and creates a session.\n4. System shows the dashboard for the user's role.", "Invalid credentials: system shows 'Invalid username or password' and stays on the login page.", "User is logged in (or logged out and session cleared)."],
  ["UC3 Manage students", "Admin", "Admin is logged in.", "1. Admin opens Students and chooses Add.\n2. Admin fills in the form.\n3. System validates the data.\n4. System creates the user account and the student record with a generated ID.\n5. System shows the updated list.", "Validation fails (bad email, level out of range, duplicate username/email): system shows the error and keeps the form data.", "Student exists in the database and can log in."],
  ["UC4 Manage courses", "Admin", "Admin is logged in.", "1. Admin opens Courses and chooses Add.\n2. Admin enters code, title, credits, capacity, semester and optionally an instructor.\n3. System validates and saves.", "Duplicate code, credits outside 1-6, capacity < 1, or capacity below current enrolment on edit: error shown.", "Course is available in the catalogue."],
  ["UC7 Register / drop own course", "Student (Admin on behalf)", "Student is logged in; courses exist.", "1. Student opens Registration.\n2. Student presses Register next to a course.\n3. System checks duplicate, capacity and 18-credit limit.\n4. System creates the enrolment and an empty grade record.\n5. System confirms.", "Already enrolled / course full / credit limit exceeded: system shows the matching message and does not enrol.", "Enrolment recorded; seats and credits updated."],
  ["UC8 Enter grades", "Instructor (Admin)", "Instructor is logged in and is assigned to the course.", "1. Instructor opens the course grades page.\n2. System lists enrolled students with current marks.\n3. Instructor edits the marks and saves.\n4. System validates ranges, stores marks, computes total and letter grade.", "Mark outside its limit or not a number: error naming the student. Instructor of another course: 403.", "Grades stored; GPA of affected students changes."],
  ["UC10 Record attendance", "Instructor (Admin)", "Instructor is logged in and assigned to the course.", "1. Instructor opens attendance and selects a date.\n2. System lists students with any existing status.\n3. Instructor selects a status per student and saves.\n4. System inserts or updates one record per student per date.", "Future or malformed date: error shown, nothing saved.", "Attendance records exist for that date."],
  ["UC9 / UC11 View grades and attendance", "Student (Admin)", "Student is logged in.", "1. Student opens Grades or Attendance.\n2. System shows marks, letters and GPA, or per-course attendance percentages.", "No data yet: system shows an empty-state message.", "Nothing changes."],
];

const TABLES = [
  ["users", [["id", "INTEGER", "PK, autoincrement"], ["username", "TEXT", "NOT NULL, UNIQUE"], ["password_hash", "TEXT", "NOT NULL"], ["role", "TEXT", "CHECK admin/instructor/student"], ["full_name", "TEXT", "NOT NULL"], ["email", "TEXT", "NOT NULL, UNIQUE"]]],
  ["students", [["id", "INTEGER", "PK"], ["user_id", "INTEGER", "FK users(id), UNIQUE, ON DELETE CASCADE"], ["student_code", "TEXT", "NOT NULL, UNIQUE"], ["department", "TEXT", "NOT NULL"], ["level", "INTEGER", "CHECK 1-5"], ["phone", "TEXT", ""], ["birth_date", "TEXT", ""]]],
  ["courses", [["id", "INTEGER", "PK"], ["code", "TEXT", "NOT NULL, UNIQUE"], ["title", "TEXT", "NOT NULL"], ["credits", "INTEGER", "CHECK 1-6"], ["capacity", "INTEGER", "CHECK > 0"], ["semester", "TEXT", "NOT NULL"], ["instructor_id", "INTEGER", "FK users(id), ON DELETE SET NULL"]]],
  ["enrollments", [["id", "INTEGER", "PK"], ["student_id", "INTEGER", "FK students(id), CASCADE"], ["course_id", "INTEGER", "FK courses(id), CASCADE"], ["enrolled_on", "TEXT", "DEFAULT today"], ["(student_id, course_id)", "", "UNIQUE"]]],
  ["grades", [["id", "INTEGER", "PK"], ["enrollment_id", "INTEGER", "FK enrollments(id), UNIQUE, CASCADE"], ["coursework", "REAL", "CHECK 0-20"], ["midterm", "REAL", "CHECK 0-30"], ["final_exam", "REAL", "CHECK 0-50"]]],
  ["attendance", [["id", "INTEGER", "PK"], ["enrollment_id", "INTEGER", "FK enrollments(id), CASCADE"], ["session_date", "TEXT", "NOT NULL"], ["status", "TEXT", "CHECK present/absent/late/excused"], ["(enrollment_id, session_date)", "", "UNIQUE"]]],
];

const JIRA = [
  ["SIS-1", "Epic", "Authentication & access control", "FR-01..04", "Sprint 1"],
  ["SIS-2", "Story", "As a user I can log in and out", "FR-01,02", "Sprint 1"],
  ["SIS-3", "Story", "As a user I can change my password", "FR-03", "Sprint 1"],
  ["SIS-4", "Story", "As the system I restrict pages by role", "FR-04", "Sprint 1"],
  ["SIS-5", "Epic", "Student management", "FR-05..08", "Sprint 1"],
  ["SIS-6", "Story", "As an admin I can add / edit / delete / search students", "FR-05,06,07", "Sprint 1"],
  ["SIS-7", "Epic", "Course management", "FR-09..11", "Sprint 2"],
  ["SIS-8", "Story", "As an admin I can manage courses and assign instructors", "FR-09,10", "Sprint 2"],
  ["SIS-9", "Epic", "Course registration", "FR-12,13", "Sprint 2"],
  ["SIS-10", "Story", "As a student I can register in and drop courses within the rules", "FR-12,13", "Sprint 2"],
  ["SIS-11", "Epic", "Grades & GPA", "FR-14..16", "Sprint 3"],
  ["SIS-12", "Story", "As an instructor I can enter grades for my courses", "FR-14,15", "Sprint 3"],
  ["SIS-13", "Story", "As a student I can see my transcript and GPA", "FR-16", "Sprint 3"],
  ["SIS-14", "Epic", "Attendance", "FR-17..19", "Sprint 3"],
  ["SIS-15", "Story", "As an instructor I can record attendance", "FR-17,18", "Sprint 3"],
  ["SIS-16", "Story", "As a student I can see my attendance percentage", "FR-19", "Sprint 3"],
  ["SIS-17", "Story", "Role dashboards", "FR-20", "Sprint 4"],
  ["SIS-18", "Task", "Automated and manual testing, bug fixing", "NFR-08", "Sprint 4"],
];

const c = [];
// cover
c.push(new Paragraph({ spacing: { before: 2200, after: 200 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: "Egyptian Chinese University", size: 30, color: "555555" })] }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [new TextRun({ text: "Faculty of Computers and Information Systems · CSC3201 Software Engineering", size: 22, color: "555555" })] }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: "Software Requirements Specification", bold: true, size: 52, color: "0D6EFD" })] }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: "Student Information System (SIS)", size: 40 })] }));
c.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [new TextRun({ text: "Phase 2 · Version 2.0 · Prepared following IEEE Std 830 / 29148 structure", size: 22 })] }));
c.push(table(["Group #", "Student name", "Student ID"], [["", "", ""], ["", "", ""], ["", "", ""], ["", "", ""]], [1500, 4526, 3000]));
c.push(p("Course instructor: Dr. Heba Hamdy · Academic year 2025/2026 (Fall)", { alignment: AlignmentType.CENTER, spacing: { before: 300 } }));
c.push(new Paragraph({ children: [new PageBreak()] }));
c.push(new Paragraph({ children: [new TextRun({ text: "Table of Contents", bold: true, size: 32 })], spacing: { after: 200 } }));
c.push(new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-2" }));
c.push(new Paragraph({ children: [new PageBreak()] }));

// 1
c.push(h1("1. Introduction"));
c.push(h2("1.1 Purpose"));
c.push(p("This document specifies the requirements and design of the Student Information System (SIS), a web application that manages students, courses, registration, grades and attendance for a university faculty. It is intended for the project team, the course instructor and teaching assistants who evaluate the project."));
c.push(h2("1.2 Scope"));
c.push(p("SIS replaces paper and spreadsheet records. Administrators maintain students and courses, students register for courses and follow their grades and attendance, and instructors enter grades and attendance for their own courses. Out of scope: online payment, timetable generation, e-learning content and e-mail notifications."));
c.push(h2("1.3 Definitions, acronyms and abbreviations"));
c.push(table(["Term", "Meaning"], [["SIS", "Student Information System"], ["SRS", "Software Requirements Specification"], ["MVC", "Model-View-Controller architectural pattern"], ["GPA", "Grade point average, weighted by course credits"], ["CRUD", "Create, read, update, delete"], ["SSD", "System sequence diagram"], ["CSRF", "Cross-site request forgery"]], [2200, 6826]));
c.push(gap());
c.push(h2("1.4 References"));
["IEEE Std 830-1998, Recommended Practice for Software Requirements Specifications.", "ISO/IEC/IEEE 29148:2018, Requirements engineering.", "Course material, CSC3201 Software Engineering, and the Phase 2 evaluation sheet.", "Flask 3 and Bootstrap 5 documentation."].forEach(t => c.push(bullet(t)));
c.push(h2("1.5 Overview"));
c.push(p("Section 2 describes the product in general terms. Section 3 lists the specific requirements and models them with use case, activity, database, class and sequence diagrams. Section 4 describes the architecture and the implementation design. Section 5 describes project management in Jira and testing."));

// 2
c.push(h1("2. Overall Description"));
c.push(h2("2.1 Product perspective"));
c.push(p("SIS is a stand-alone web application. The browser talks to a Flask server that stores data in a SQLite database. It has no external system interfaces."));
c.push(h2("2.2 Product functions"));
["Authentication and role-based access control", "Student management", "Course management", "Course registration with business rules", "Grades, letter grades and GPA", "Attendance tracking", "Role-specific dashboards"].forEach(t => c.push(bullet(t)));
c.push(h2("2.3 User classes"));
c.push(table(["User", "Description", "Main capabilities"], [
  ["Admin", "Registrar / faculty staff", "Manage students and courses, register students, view transcripts and attendance"],
  ["Instructor", "Teaching staff", "See own courses and rosters, enter grades, record attendance"],
  ["Student", "Enrolled student", "Register / drop courses, view own profile, grades, GPA and attendance"]], [1600, 2900, 4526]));
c.push(gap());
c.push(h2("2.4 Operating environment"));
c.push(p("Server: Python 3.10+, Flask 3, SQLite 3. Client: any modern browser (Chrome, Edge, Firefox, Safari) on desktop or mobile."));
c.push(h2("2.5 Design constraints"));
["Must follow the MVC pattern and use HTML with Bootstrap for the front end.", "No external database server is required.", "Business rules: maximum 18 credits per student; grade weights 20 / 30 / 50."].forEach(t => c.push(bullet(t)));
c.push(h2("2.6 Assumptions and dependencies"));
["Accounts of instructors are created by the system administrator (seeded or by script).", "Course prerequisites and timetable conflicts are not modelled.", "The browser has internet access to load Bootstrap from the CDN."].forEach(t => c.push(bullet(t)));

// 3
c.push(h1("3. Specific Requirements"));
c.push(h2("3.1 Functional requirements"));
c.push(table(["ID", "Module", "Requirement", "Priority"], FR, [800, 1300, 6026, 900]));
c.push(gap());
c.push(h2("3.2 Non-functional requirements"));
c.push(table(["ID", "Category", "Requirement"], NFR, [900, 1500, 6626]));
c.push(gap());
c.push(h2("3.3 External interface requirements"));
c.push(bullet("User interface: responsive Bootstrap 5 pages, a navigation bar that depends on the user's role, flash messages for success and errors, confirmation dialogs before deleting or dropping."));
c.push(bullet("Hardware interface: none."));
c.push(bullet("Software interface: SQLite through Python's sqlite3 module; HTTP/HTML between browser and server."));

c.push(h2("3.4 Use case model"));
c.push(h3("3.4.1 Use case diagram (general use cases)"));
c.push(...img("usecase", "Figure 1 - Use case diagram of SIS"));
c.push(h3("3.4.2 Detailed use case descriptions"));
UC.forEach(u => {
  c.push(table(["", u[0]], [["Actor", u[1]], ["Precondition", u[2]], ["Main flow", u[3]], ["Alternative / exception flow", u[4]], ["Postcondition", u[5]]], [2200, 6826]));
  c.push(gap());
});

c.push(h2("3.5 Activity diagrams"));
c.push(...img("act_admin_student", "Figure 2 - Activity: admin adds a student", 4.2, 6.5));
c.push(...img("act_register", "Figure 3 - Activity: student registers in a course", 3.6, 7.5));
c.push(...img("act_grades", "Figure 4 - Activity: instructor enters grades", 4.2, 7));
c.push(...img("act_attendance", "Figure 5 - Activity: instructor records attendance", 3.6, 7.5));

c.push(h2("3.6 Database specification"));
c.push(p("The database has six tables. Constraints in the schema duplicate the main business rules so that data stays valid even if the application is bypassed."));
c.push(...img("erd", "Figure 6 - Entity relationship diagram (updated)", 5.0, 8.0));
TABLES.forEach(([name, cols]) => {
  c.push(h3(`Table ${name}`));
  c.push(table(["Column", "Type", "Constraints"], cols, [3000, 1600, 4426]));
  c.push(gap());
});

c.push(h2("3.7 Class diagram (analysis / design)"));
c.push(...img("class_design", "Figure 7 - Domain class diagram (updated)"));

c.push(h2("3.8 Sequence diagrams"));
c.push(h3("3.8.1 System sequence diagrams (SSDs)"));
c.push(...img("ssd_login", "Figure 8 - SSD: login and logout", 4.2, 5));
c.push(...img("ssd_register", "Figure 9 - SSD: register and drop a course", 4.2, 5));
c.push(...img("ssd_grades", "Figure 10 - SSD: enter grades", 4.2, 5));
c.push(...img("ssd_attendance", "Figure 11 - SSD: record attendance", 4.2, 5));
c.push(h3("3.8.2 Design sequence diagrams"));
c.push(...img("seq_register", "Figure 12 - Sequence: course registration"));
c.push(...img("seq_grades", "Figure 13 - Sequence: saving grades"));

// 4
c.push(h1("4. System Architecture and Implementation Design"));
c.push(h2("4.1 Architecture and applied patterns"));
c.push(p("SIS uses a layered, three-tier web architecture whose application layer follows the Model-View-Controller pattern:"));
c.push(bullet("View - Jinja2 templates with Bootstrap 5; they only display data and contain no business rules."));
c.push(bullet("Controller - Flask blueprints, one per module; they read the request, check permissions, call the model and choose the template."));
c.push(bullet("Model - one class per module; it validates data, applies the business rules and runs SQL. This is the only layer that touches the database."));
c.push(...img("architecture", "Figure 14 - System architecture (layered MVC)", 6.0, 6.5));
c.push(h2("4.2 Design patterns used"));
c.push(table(["Pattern", "Where", "Benefit"], [
  ["Factory Method", "create_app() in sis/__init__.py", "Builds the application with any configuration, e.g. a temporary database for tests."],
  ["Strategy", "GradingStrategy / StandardScale in grade_model.py", "The grading scale can be replaced without changing GradeModel."],
  ["Repository / Data Mapper style", "Model classes (StudentModel, CourseModel...)", "Controllers never write SQL; persistence is isolated."],
  ["Decorator", "login_required, roles_required", "Reusable access control applied to each route."],
  ["Front Controller (Flask routing)", "Blueprints registered in the factory", "Single entry point that dispatches to module controllers."]], [2300, 3300, 3426]));
c.push(gap());
c.push(h2("4.3 Implementation class diagram (MVC)"));
c.push(...img("class_impl_rot", "Figure 15 - Implementation class diagram with MVC (rotated 90°)", 6.2, 8.6));
c.push(h2("4.4 Modules"));
c.push(table(["#", "Module", "Model", "Controller", "Views", "Status"], [
  ["1", "Authentication & roles", "user_model.py", "auth_controller.py, auth.py", "auth/login, auth/password", "Worked & tested"],
  ["2", "Student management", "student_model.py", "student_controller.py", "students/list, form, profile", "Worked & tested"],
  ["3", "Course management", "course_model.py", "course_controller.py", "courses/list, form, detail", "Worked & tested"],
  ["4", "Registration", "enrollment_model.py", "enrollment_controller.py", "enrollments/index", "Worked & tested"],
  ["5", "Grades & GPA", "grade_model.py", "grade_controller.py", "grades/course, transcript", "Worked & tested"],
  ["6", "Attendance", "attendance_model.py", "attendance_controller.py", "attendance/course, summary", "Worked & tested"],
  ["7", "Dashboard", "(uses models)", "dashboard_controller.py", "dashboard.html", "Worked & tested"]], [400, 1700, 1500, 1900, 2100, 1426]));
c.push(gap());
c.push(h2("4.5 Front-end design"));
c.push(p("All functions have HTML pages built with Bootstrap 5: login, dashboard (3 variants), student list / form / profile, course list / form / roster, registration, grade entry, transcript, attendance entry and attendance summary. The layout uses the responsive grid and a collapsing navbar, so it works on phones and desktops. Screenshots are in the project poster and in the test video."));
c.push(h2("4.6 Additional UML diagrams"));
c.push(...img("object", "Figure 16 - Object diagram (one student registered in one course)", 4.5, 5));
c.push(...img("communication", "Figure 17 - Communication diagram for course registration", 5.0, 5));

// 5
c.push(h1("5. Project Management and Testing"));
c.push(h2("5.1 Jira backlog"));
c.push(p("Work was planned in Jira (Scrum project key SIS). The table lists the epics and stories and the requirements they cover; the same data is in docs/jira_import.csv, which can be imported into Jira with Settings > System > External System Import > CSV. Record the Jira board link here before submission:  ____________________________"));
c.push(table(["Key", "Type", "Summary", "Requirements", "Sprint"], JIRA, [800, 800, 4500, 1700, 1226]));
c.push(gap());
c.push(h2("5.2 Testing"));
c.push(p("Testing has two parts. (1) 47 automated tests (pytest) run against a temporary database and cover every module, role restrictions, validation and business rules. (2) The manual test-case table in SIS_Test_Cases.xlsx lists 40 cases with steps, test data and expected results; they are executed by hand in the browser while recording the demonstration video."));
c.push(h2("5.3 How to run"));
["Install Python 3.10+ and run: pip install -r requirements.txt", "Create demo data: flask --app run.py init-db", "Start the server: python run.py and open http://127.0.0.1:5000", "Demo accounts: admin / admin123, dr.heba / teach123, ahmed / student123", "Run the tests: python -m pytest"].forEach(t => c.push(bullet(t)));

const doc = new Document({
  creator: "SIS Project Team", title: "SIS - Software Requirements Specification",
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: "Arial", size: 32, bold: true, color: "0D6EFD" }, paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: "Arial", size: 26, bold: true }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: "Arial", size: 23, bold: true, color: "444444" }, paragraph: { spacing: { before: 200, after: 100 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [{ reference: "b", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: "SIS - SRS v2.0 · Page ", size: 18, color: "777777" }), new TextRun({ children: [PageNumber.CURRENT], size: 18, color: "777777" })] })] }) },
    children: c,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync("SIS_SRS_Phase2.docx", b); console.log("written"); });
