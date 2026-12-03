
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "school_register.db"


def connect_db():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _columns(connection, table_name):
    return {
        row[1]
        for row in connection.execute(
            f"PRAGMA table_info({table_name})"
        )
    }


def create_tables():
    """Create tables and safely add new columns to older databases."""
    with connect_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS learners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admission_number TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                gender TEXT
            )
        """)

        columns = _columns(connection, "learners")

        if "date_admitted" not in columns:
            connection.execute(
                "ALTER TABLE learners ADD COLUMN date_admitted TEXT"
            )

        if "date_withdrawn" not in columns:
            connection.execute(
                "ALTER TABLE learners ADD COLUMN date_withdrawn TEXT"
            )

        if "active" not in columns:
            connection.execute("""
                ALTER TABLE learners
                ADD COLUMN active INTEGER NOT NULL DEFAULT 1
            """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                attendance_date TEXT NOT NULL,
                status TEXT NOT NULL
                    CHECK(status IN (
                        'Present', 'Absent', 'Late', 'Excused'
                    )),
                UNIQUE(learner_id, attendance_date),
                FOREIGN KEY(learner_id)
                    REFERENCES learners(id)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS school_roll (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name TEXT NOT NULL,
                term TEXT NOT NULL,
                year INTEGER NOT NULL,
                opening_roll INTEGER NOT NULL DEFAULT 0,
                UNIQUE(class_name, term, year)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS roll_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                class_name TEXT NOT NULL,
                movement_date TEXT NOT NULL,
                movement_type TEXT NOT NULL
                    CHECK(movement_type IN (
                        'Admission', 'Withdrawal'
                    )),
                learner_name TEXT NOT NULL,
                admission_number TEXT,
                notes TEXT
            )
        """)


def add_learner(admission_number, full_name, class_name, gender):
    try:
        with connect_db() as connection:
            connection.execute("""
                INSERT INTO learners (
                    admission_number,
                    full_name,
                    class_name,
                    gender,
                    date_admitted,
                    active
                )
                VALUES (?, ?, ?, ?, date('now','localtime'), 1)
            """, (
                admission_number.strip(),
                full_name.strip(),
                class_name.strip(),
                gender
            ))

        return True, "Learner registered successfully!"

    except sqlite3.IntegrityError:
        return False, "That admission number already exists."

    except sqlite3.Error as error:
        return False, f"Could not register learner: {error}"


def update_learner(
    learner_id,
    admission_number,
    full_name,
    class_name,
    gender
):
    try:
        with connect_db() as connection:
            cursor = connection.execute("""
                UPDATE learners
                SET admission_number = ?,
                    full_name = ?,
                    class_name = ?,
                    gender = ?
                WHERE id = ?
            """, (
                admission_number.strip(),
                full_name.strip(),
                class_name.strip(),
                gender,
                learner_id
            ))

            if cursor.rowcount == 0:
                return False, "Learner record was not found."

        return True, "Learner details updated successfully!"

    except sqlite3.IntegrityError:
        return False, "That admission number is already in use."

    except sqlite3.Error as error:
        return False, f"Could not update learner: {error}"


def delete_learner(learner_id):
    """Archive a learner without deleting their attendance history."""
    try:
        with connect_db() as connection:
            cursor = connection.execute("""
                UPDATE learners
                SET active = 0,
                    date_withdrawn = COALESCE(
                        date_withdrawn,
                        date('now','localtime')
                    )
                WHERE id = ?
            """, (learner_id,))

            if cursor.rowcount == 0:
                return False, "Learner record was not found."

        return True, (
            "Learner archived. Attendance history has been preserved."
        )

    except sqlite3.Error as error:
        return False, f"Could not archive learner: {error}"


def get_learners(include_inactive=False):
    with connect_db() as connection:
        query = """
            SELECT id, admission_number, full_name,
                   class_name, COALESCE(gender, ''), active
            FROM learners
        """

        if not include_inactive:
            query += " WHERE active = 1"

        query += " ORDER BY full_name COLLATE NOCASE ASC"

        return connection.execute(query).fetchall()


def get_classes(include_inactive=False):
    with connect_db() as connection:
        query = "SELECT DISTINCT class_name FROM learners"

        if not include_inactive:
            query += " WHERE active = 1"

        query += " ORDER BY class_name COLLATE NOCASE"

        return [
            row[0]
            for row in connection.execute(query).fetchall()
        ]


def get_attendance(class_name, attendance_date):
    with connect_db() as connection:
        return connection.execute("""
            SELECT
                l.id,
                l.admission_number,
                l.full_name,
                a.status
            FROM learners l
            LEFT JOIN attendance a
                ON a.learner_id = l.id
                AND a.attendance_date = ?
            WHERE l.class_name = ?
                AND l.active = 1
            ORDER BY l.full_name COLLATE NOCASE
        """, (attendance_date, class_name)).fetchall()


def save_attendance(attendance_date, records):
    try:
        with connect_db() as connection:
            for learner_id, status in records:
                connection.execute("""
                    INSERT INTO attendance (
                        learner_id,
                        attendance_date,
                        status
                    )
                    VALUES (?, ?, ?)
                    ON CONFLICT(learner_id, attendance_date)
                    DO UPDATE SET status = excluded.status
                """, (learner_id, attendance_date, status))

        return True, "Attendance saved successfully!"

    except sqlite3.Error as error:
        return False, f"Could not save attendance: {error}"


def attendance_summary(class_name, start_date, end_date):
    with connect_db() as connection:
        return connection.execute("""
            SELECT
                l.admission_number,
                l.full_name,
                SUM(CASE WHEN a.status = 'Present'
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status = 'Absent'
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status = 'Late'
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status = 'Excused'
                    THEN 1 ELSE 0 END),
                COUNT(a.id)
            FROM learners l
            LEFT JOIN attendance a
                ON a.learner_id = l.id
                AND a.attendance_date BETWEEN ? AND ?
            WHERE l.class_name = ?
                AND l.active = 1
            GROUP BY l.id, l.admission_number, l.full_name
            ORDER BY l.full_name COLLATE NOCASE
        """, (start_date, end_date, class_name)).fetchall()


def get_daily_summary(class_name, attendance_date):
    with connect_db() as connection:
        return connection.execute("""
            SELECT
                SUM(CASE WHEN a.status = 'Present'
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status = 'Absent'
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status = 'Late'
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN a.status = 'Excused'
                    THEN 1 ELSE 0 END)
            FROM learners l
            LEFT JOIN attendance a
                ON a.learner_id = l.id
                AND a.attendance_date = ?
            WHERE l.class_name = ?
                AND l.active = 1
        """, (attendance_date, class_name)).fetchone()


def save_opening_roll(class_name, term, year, opening_roll):
    try:
        with connect_db() as connection:
            connection.execute("""
                INSERT INTO school_roll (
                    class_name, term, year, opening_roll
                )
                VALUES (?, ?, ?, ?)
                ON CONFLICT(class_name, term, year)
                DO UPDATE SET opening_roll = excluded.opening_roll
            """, (
                class_name.strip(),
                term,
                int(year),
                int(opening_roll)
            ))

        return True, "Opening roll saved."

    except (sqlite3.Error, ValueError) as error:
        return False, f"Could not save opening roll: {error}"


def term_start(year, term):
    dates = {
        "Term 1": f"{year}-01-01",
        "Term 2": f"{year}-05-01",
        "Term 3": f"{year}-09-01"
    }
    return dates.get(term, f"{year}-01-01")


def term_end(year, term):
    dates = {
        "Term 1": f"{year}-04-30",
        "Term 2": f"{year}-08-31",
        "Term 3": f"{year}-12-31"
    }
    return dates.get(term, f"{year}-12-31")


def add_roll_movement(
    class_name,
    movement_date,
    movement_type,
    learner_name,
    admission_number="",
    notes=""
):
    try:
        with connect_db() as connection:
            connection.execute("""
                INSERT INTO roll_movements (
                    class_name,
                    movement_date,
                    movement_type,
                    learner_name,
                    admission_number,
                    notes
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                class_name,
                movement_date,
                movement_type,
                learner_name.strip(),
                admission_number.strip(),
                notes.strip()
            ))

        return True, f"{movement_type} recorded."

    except sqlite3.Error as error:
        return False, f"Could not record movement: {error}"


def get_school_roll(class_name, term, year):
    with connect_db() as connection:
        row = connection.execute("""
            SELECT opening_roll
            FROM school_roll
            WHERE class_name = ? AND term = ? AND year = ?
        """, (class_name, term, int(year))).fetchone()

        opening = row[0] if row else 0

        if term == "Full Year":
            start = f"{year}-01-01"
            end = f"{year}-12-31"
        else:
            start = term_start(year, term)
            end = term_end(year, term)

        admissions, withdrawals = connection.execute("""
            SELECT
                SUM(CASE WHEN movement_type = 'Admission'
                    THEN 1 ELSE 0 END),
                SUM(CASE WHEN movement_type = 'Withdrawal'
                    THEN 1 ELSE 0 END)
            FROM roll_movements
            WHERE class_name = ?
                AND movement_date BETWEEN ? AND ?
        """, (class_name, start, end)).fetchone()

        admissions = admissions or 0
        withdrawals = withdrawals or 0

        closing = opening + admissions - withdrawals

        return opening, admissions, withdrawals, closing


def get_movements(class_name, term, year):
    if term == "Full Year":
        start = f"{year}-01-01"
        end = f"{year}-12-31"
    else:
        start = term_start(year, term)
        end = term_end(year, term)

    with connect_db() as connection:
        return connection.execute("""
            SELECT
                movement_date,
                movement_type,
                learner_name,
                admission_number,
                COALESCE(notes, '')
            FROM roll_movements
            WHERE class_name = ?
                AND movement_date BETWEEN ? AND ?
            ORDER BY movement_date DESC, id DESC
        """, (class_name, start, end)).fetchall()
