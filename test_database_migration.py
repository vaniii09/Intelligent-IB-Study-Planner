from database.database import create_database, get_connection, get_task

print("\n--- DATABASE MIGRATION TESTS ---")

# Record the existing number of tasks
connection = get_connection()
cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM Tasks")
original_count = cursor.fetchone()[0]

connection.close()

# Test 1: Run migrations twice
try:
    create_database()
    create_database()

    print("DB-17: Migration runs twice - PASS")

except Exception as error:
    print("DB-17: Migration runs twice - FAIL")
    print(error)
    raise

# Test 2: Check required columns
connection = get_connection()
cursor = connection.cursor()

cursor.execute("PRAGMA table_info(Tasks)")

columns = [row["name"] for row in cursor.fetchall()]

required_columns = [
    "completed_date",
    "archived",
    "parent_task_id"
]

for column in required_columns:
    if column in columns:
        print(f"Column {column} - PASS")
    else:
        print(f"Column {column} - FAIL")

# Test 3: Check existing task records
cursor.execute("SELECT COUNT(*) FROM Tasks")
new_count = cursor.fetchone()[0]

connection.close()

if original_count == new_count:
    print("DB-22: Existing task records preserved - PASS")
else:
    print("DB-22: Existing task records preserved - FAIL")

# Test 4: Check get_task()
connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT task_id
    FROM Tasks
    ORDER BY task_id
    LIMIT 1
""")

row = cursor.fetchone()
connection.close()

if row:
    task = get_task(row["task_id"])

    if "parent_task_id" in task.keys():
        print("DB-23: get_task retrieves parent_task_id - PASS")
    else:
        print("DB-23: get_task retrieves parent_task_id - FAIL")
else:
    print("DB-23: SKIPPED - No existing tasks to retrieve")

print("\n--- TESTING COMPLETE ---")