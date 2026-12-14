
# School Register Management System

An offline Windows desktop application built with Python, PySide6 and SQLite.

## Features

- Register, edit, search and archive learners
- Sort learners alphabetically
- Mark daily attendance
- Record Present, Absent, Late and Excused
- Generate attendance summaries for a date range
- Export attendance reports to CSV
- Record opening school roll, admissions and withdrawals
- Calculate closing roll
- Store data locally in SQLite

## How to run

1. Install Python 3.11 or newer.
2. Open this folder in VS Code.
3. Double-click run.bat.
4. The first run creates a virtual environment and installs PySide6.
5. The app creates school_register.db in this folder.

## Vercel

This application is a PySide6 desktop program and cannot be hosted directly
on Vercel. The repository includes a small `index.html` page so Vercel serves
a valid root page instead of a 404. A browser version requires rebuilding the
user interface and database access for a web framework.

## GitHub Pages

The repository includes a working browser interface in `index.html`. The
GitHub Actions workflow automatically deploys it to GitHub Pages after a push
to `main`. It uses browser local storage for demonstrations and does not
connect to the desktop application's SQLite database.

## Important notes

- Back up school_register.db before changing application files.
- Archiving a learner preserves their attendance history.
- Attendance reports count saved attendance entries.
- Unmarked attendance dates are not automatically counted as absences.
- The opening roll must be entered by the school.
- Record admissions and withdrawals for the relevant class and period.
- The closing roll is opening roll + admissions - withdrawals.
- The term date ranges in database.py are examples and should be
  adjusted to match your school's official calendar.
