# Smart Internship Management System (DTI412 Lab 05)

Django 5.x project: custom user model, session authentication, role-based
access control (Student / Lecturer / Admin), `.env` secret protection, and
Advanced Practical Challenges A-D.

Team (DTI412 SEC 321)

| Name | Student ID |
|---|---|
| Twal Tar Lynn | 240702403770 |
| Phyu Myat Thadar | 240702403653 |

## Quick start

```bash
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt  # django + python-dotenv
cp .env.example .env             # Windows: copy .env.example .env

python manage.py makemigrations
python manage.py migrate         # also creates the Student/Lecturer/Admin groups
python manage.py seed_demo       # optional demo accounts + sample requests
python manage.py runserver       # http://127.0.0.1:8000
```

Demo accounts (after `seed_demo`, password `Demo@12345`):
`student1`, `student2`, `lecturer1`, `admin1` (superuser).
To create your own superuser: `python manage.py createsuperuser`.

## Pages

| URL | Who | Purpose |
|---|---|---|
| `/login/`, `/logout/` | everyone | session authentication |
| `/register/` | anonymous | Challenge B - student registration |
| `/dashboard/` | logged in | Challenge C - role-specific widgets |
| `/profile/` | logged in | Challenge A - profile page |
| `/lecturer/` | Lecturer | Part 5 - protected area (403 otherwise) |
| `/admin-controls/` | Admin | user controls (403 otherwise) |
| `/requests/new/`, `/requests/mine/` | Student | Challenge D - create / track |
| `/requests/review/` | Lecturer | Challenge D - approve / reject |
| `/requests/all/` | Admin | Challenge D - monitor all |
| `/admin/` | Admin | Django Admin |

## Verify

```bash
python manage.py check    # System check identified no issues (0 silenced).
python manage.py test     # runs the automated test-suite
```

## Git

`.env`, `venv/` and `db.sqlite3` are listed in `.gitignore` - run `git status`
before pushing to confirm they do not appear.

Note: `student_id` allows 20 characters (the manual suggests 10) because
student IDs have 12 digits.
