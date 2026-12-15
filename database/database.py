import sqlite3
from datetime import datetime, timedelta

DATABASE_NAME = "database/planner.db"

def get_connection():
    """
    Creates and returns a connection to the database.
    Allows database records to be accessed using column names.
    """

    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row

    return connection


def create_database():
    """
    Creates every table required by the planner.
    """

    connection = get_connection()
    cursor = connection.cursor()

    # -------------------------
    # Subjects
    # -------------------------

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Subjects(

        subject_id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT NOT NULL,

        level TEXT NOT NULL
    )
    """)

    # -------------------------
    # Availability
    # -------------------------

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Availability(

        day TEXT PRIMARY KEY,

        hours INTEGER NOT NULL
    )
    """)

    # -------------------------
    # Tasks
    # -------------------------

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Tasks(

        task_id INTEGER PRIMARY KEY AUTOINCREMENT,

        title TEXT NOT NULL,

        subject TEXT NOT NULL,

        task_type TEXT NOT NULL,

        deadline TEXT NOT NULL,

        estimated_hours REAL NOT NULL,

        priority REAL DEFAULT 0,

        completed INTEGER DEFAULT 0
    )
    """)
        # -------------------------
    # Database Migration
    # -------------------------

    cursor.execute("PRAGMA table_info(Tasks)")

    columns = [
        row["name"]
        for row in cursor.fetchall()
    ]

    if "completed_date" not in columns:
        cursor.execute("""
            ALTER TABLE Tasks
            ADD COLUMN completed_date TEXT
        """)

    if "archived" not in columns:
        cursor.execute("""
            ALTER TABLE Tasks
            ADD COLUMN archived INTEGER DEFAULT 0
        """)

    # AI assistance: ChatGPT helped me understand and implement
    # database migrations for the task completion and archive
    # fields, as well as linking milestone tasks to parent tasks.
    # I adapted and tested the implementation.

    if "parent_task_id" not in columns:
        cursor.execute("""
            ALTER TABLE Tasks
            ADD COLUMN parent_task_id INTEGER
        """)
    connection.commit()
    connection.close()


def save_subjects(subjects, levels):
    """
    Saves the user's chosen subjects.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM Subjects")

    for subject in subjects:
        cursor.execute(
            """
            INSERT INTO Subjects(name, level)
            VALUES (?, ?)
            """,
            (
                subject,
                levels[subject]
            )
        )

    connection.commit()
    connection.close()


def save_availability(availability):
    """
    Saves the user's available study hours for each day.

    Validates all values before modifying the database.
    """

    valid_days = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    validated_hours = {}

    # Validate all availability values first

    for day in valid_days:

        if day not in availability:
            raise ValueError(f"Missing availability for {day}.")

        try:
            hours = int(availability[day].get())

        except (ValueError, TypeError):
            raise ValueError(
                f"Availability for {day} must be a whole number."
            )

        if hours < 0 or hours > 12:
            raise ValueError(
                f"Availability for {day} must be between 0 and 12."
            )

        validated_hours[day] = hours

    # Only access the database after validation succeeds

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("DELETE FROM Availability")

        for day, hours in validated_hours.items():

            cursor.execute(
                """
                INSERT INTO Availability(day, hours)
                VALUES (?, ?)
                """,
                (day, hours)
            )

        connection.commit()

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


def load_subjects():
    """
    Returns every saved subject.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, level
        FROM Subjects
    """)

    data = cursor.fetchall()

    connection.close()

    return data

def get_subject_level(subject):
    """
    Returns the HL/SL level for a subject.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT level
        FROM Subjects
        WHERE name = ?
        """,
        (subject,)
    )

    result = cursor.fetchone()

    connection.close()

    if result:
        return result["level"]

    return "SL"

def load_availability():
    """
    Returns all saved availability.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT day, hours
        FROM Availability
    """)

    data = cursor.fetchall()

    connection.close()

    return data

# AI assistance: ChatGPT helped me understand how to retrieve and return SQLite's automatically generated task ID.
# I implemented and tested the modification.
def save_task(title, subject, task_type, deadline, hours, priority, parent_task_id=None):
    """
    Saves a task to the database and returns its task ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO Tasks
        (
            title,
            subject,
            task_type,
            deadline,
            estimated_hours,
            priority,
            parent_task_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            subject,
            task_type,
            deadline,
            float(hours),
            priority,
            parent_task_id
        )
    )

    # Retrieve the ID generated for the new task
    task_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return task_id
def load_tasks():
    """
    Returns every task saved in the database.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            task_id,
            title,
            subject,
            task_type,
            deadline,
            estimated_hours,
            priority,
            completed,
            completed_date,
            archived,
            parent_task_id
        FROM Tasks
        ORDER BY deadline
    """)

    tasks = cursor.fetchall()

    connection.close()

    return tasks

def get_task(task_id):
    """
    Returns one task from the database.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            task_id,
            title,
            subject,
            task_type,
            deadline,
            estimated_hours,
            priority,
            completed,
            completed_date,
            archived,
            parent_task_id
        FROM Tasks
        WHERE task_id = ?
        """,
        (task_id,)
    )

    task = cursor.fetchone()

    connection.close()

    return task

def get_dashboard_statistics():
    """
    Returns dashboard statistics.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) AS total
        FROM Tasks
        WHERE archived = 0
        """
    )

    total = cursor.fetchone()["total"]

    cursor.execute(
        """
        SELECT COUNT(*) AS completed
        FROM Tasks
        WHERE completed = 1 AND archived = 0
        """
    )
    completed = cursor.fetchone()["completed"]

    pending = total - completed

    cursor.execute(
        """
        SELECT title, priority
        FROM Tasks
        WHERE completed = 0 AND archived = 0
        ORDER BY priority DESC
        LIMIT 1
        """
    )

    highest = cursor.fetchone()

    if total == 0:
        progress = 0
    else:
        progress = (completed / total) * 100

    connection.close()

    return (
        total,
        completed,
        pending,
        highest,
        progress
    )

def delete_task(task_id):
    """
    Deletes a task from the database.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM Tasks
        WHERE task_id = ?
        """,
        (task_id,)
    )

    connection.commit()
    connection.close()

# AI assistance: ChatGPT helped me implement completion checks
# so completing a parent task completes its milestones, and
# completing all milestones automatically completes the parent.
def mark_task_complete(task_id):
    connection = get_connection()
    cursor = connection.cursor()

    today = datetime.now().strftime("%Y-%m-%d")

    # NEW: Checks whether the selected task has a parent
    cursor.execute(
        "SELECT parent_task_id FROM Tasks WHERE task_id = ?",
        (task_id,)
    )
    task = cursor.fetchone()
    parent_task_id = task["parent_task_id"]

    # EXISTING: Complete the selected task and its child milestones
    cursor.execute(
        """
        UPDATE Tasks
        SET completed = 1, completed_date = ?
        WHERE task_id = ? OR parent_task_id = ?
        """,
        (today, task_id, task_id)
    )

    # NEW: Checks whether all milestones belonging to the parent are complete
    if parent_task_id is not None:
        cursor.execute(
            """
            SELECT COUNT(*) AS incomplete_count
            FROM Tasks
            WHERE parent_task_id = ? AND completed = 0
            """,
            (parent_task_id,)
        )

        incomplete_count = cursor.fetchone()["incomplete_count"]

        # NEW: Complete the parent if no milestones remain
        if incomplete_count == 0:
            cursor.execute(
                """
                UPDATE Tasks
                SET completed = 1, completed_date = ?
                WHERE task_id = ?
                """,
                (today, parent_task_id)
            )

    connection.commit()
    connection.close()

def has_completed_setup():
    """
    Checks whether the initial setup information has been saved.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) AS total FROM Subjects"
    )

    subject_count = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) AS total FROM Availability"
    )

    availability_count = cursor.fetchone()["total"]

    connection.close()

    return subject_count > 0 and availability_count == 7

def update_task(task_id, title, subject, task_type, deadline, hours, priority):
    """
    Updates an existing task in the database.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE Tasks
        SET
            title = ?,
            subject = ?,
            task_type = ?,
            deadline = ?,
            estimated_hours = ?,
            priority = ?
        WHERE task_id = ?
        """,
        (
            title,
            subject,
            task_type,
            deadline,
            float(hours),
            priority,
            task_id
        )
    )

    connection.commit()
    connection.close()
def update_task_priority(task_id, priority):
    """
    Updates the priority score of an existing task.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE Tasks
        SET priority = ?
        WHERE task_id = ?
        """,
        (priority, task_id)
    )

    connection.commit()
    connection.close()

def update_subject_level(subject, level):
    """
    Updates a subject's HL/SL level.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE Subjects
        SET level = ?
        WHERE name = ?
        """,
        (
            level,
            subject
        )
    )

    connection.commit()
    connection.close()


def update_availability(day, hours):
    """
    Updates the available study hours for a day.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE Availability
        SET hours = ?
        WHERE day = ?
        """,
        (
            int(hours),
            day
        )
    )

    connection.commit()
    connection.close() 

def search_tasks(search="", subject="All", status="All", sort="Priority"):
    """
    Searches, filters and sorts tasks using their database records.
    """

    tasks = load_tasks()

    # --------------------------------------------------
    # Remove archived tasks unless requested
    # --------------------------------------------------

    if status != "Archived":

        tasks = [
            task for task in tasks
            if not task["archived"]
        ]

    # --------------------------------------------------
    # Search
    # --------------------------------------------------

    if search:

        tasks = [
            task for task in tasks
            if search.lower() in task["title"].lower()
        ]

    # --------------------------------------------------
    # Subject Filter
    # --------------------------------------------------

    if subject != "All":

        tasks = [
            task for task in tasks
            if task["subject"] == subject
        ]

    # --------------------------------------------------
    # Status Filter
    # --------------------------------------------------

    if status == "Completed":

        tasks = [
            task for task in tasks
            if task["completed"] and not task["archived"]
        ]

    elif status == "Pending":

        tasks = [
            task for task in tasks
            if not task["completed"] and not task["archived"]
        ]

    elif status == "Archived":

        tasks = [
            task for task in tasks
            if task["archived"]
        ]

    # --------------------------------------------------
    # Sorting
    # --------------------------------------------------

    if sort == "Priority":

        tasks.sort(
            key=lambda task: task["priority"] or 0,
            reverse=True
        )

    elif sort == "Deadline":

        tasks.sort(
            key=lambda task: task["deadline"]
        )

    elif sort == "Title":

        tasks.sort(
            key=lambda task: task["title"].lower()
        )

    elif sort == "Subject":

        tasks.sort(
            key=lambda task: task["subject"]
        )

    return tasks
def archive_old_tasks():
    """
    Moves completed tasks older than 7 days to the archive.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cutoff = (
        datetime.now() - timedelta(days=7)
    ).strftime("%Y-%m-%d")

    cursor.execute(
        """
        UPDATE Tasks
        SET archived = 1
        WHERE
            completed = 1
            AND archived = 0
            AND completed_date IS NOT NULL
            AND completed_date <= ?
        """,
        (cutoff,)
    )

    connection.commit()
    connection.close()