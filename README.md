# Student Information System (SIS) – CSC3201 Phase 2

Flask + SQLite web app, MVC structure, Bootstrap 5 front end.

## Run
```
pip install -r requirements.txt
flask --app run.py init-db      # creates instance/sis.sqlite with demo data
python run.py                   # http://127.0.0.1:5000
python -m pytest                # 47 automated tests
```
Demo accounts: `admin / admin123`, `dr.heba / teach123`, `dr.omar / teach123`, `ahmed / student123` (also sara, youssef, mariam).

## Structure
- `sis/models/` – Model: business rules + SQL (one class per module)
- `sis/controllers/` – Controller: Flask blueprints + access control
- `sis/templates/` – View: Jinja2 + Bootstrap 5
- `sis/schema.sql` – database schema
- `tests/` – pytest suite (TC-01…TC-40 match docs/SIS_Test_Cases.xlsx)
- `docs/` – SRS (docx), diagrams (PNG + source), test cases, Jira import CSV

## Modules (7)
Authentication & roles · Students · Courses · Registration · Grades & GPA · Attendance · Dashboard

## Design patterns
Factory Method (`create_app`), Strategy (`GradingStrategy`), Repository-style models, Decorator (`roles_required`).
