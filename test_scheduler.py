import logic
from datetime import datetime, timedelta


# Create sample tasks for testing
def create_task(title, subject, deadline, hours, priority=5):

    return {
        "task_id": 1,
        "title": title,
        "subject": subject,
        "deadline": deadline,
        "estimated_hours": hours,
        "priority": priority,
        "completed": 0,
        "archived": 0,
        "parent_task_id": None
    }


# Run the scheduler with controlled test data
def run_test(tasks, daily_hours):

    # Prevent the tests from changing the actual database
    logic.refresh_task_priorities = lambda: None
    logic.load_tasks = lambda: tasks

    logic.get_weekly_hours = lambda: {
        "Monday": daily_hours,
        "Tuesday": daily_hours,
        "Wednesday": daily_hours,
        "Thursday": daily_hours,
        "Friday": daily_hours,
        "Saturday": daily_hours,
        "Sunday": daily_hours
    }

    return logic.generate_study_plan()


# Calculate total scheduled hours
def calculate_scheduled_hours(study_plan):

    total = 0

    for date in study_plan:

        for task_name, subject, hours in study_plan[date]:

            total += hours

    return total


# Calculate scheduled hours for a specific task
def calculate_task_hours(study_plan, task_name):

    total = 0

    for date in study_plan:

        for title, subject, hours in study_plan[date]:

            if title == task_name:
                total += hours

    return total


# -------------------------------------------------
# SP-01: Task due today with 2 hours required
# -------------------------------------------------

print("\nSP-01: Task due today with 2 hours required")

today = datetime.today().date()

task = create_task(
    "Due Today",
    "Physics",
    today.strftime("%Y-%m-%d"),
    2
)

study_plan, unscheduled = run_test([task], 2)

scheduled = calculate_task_hours(
    study_plan,
    "Due Today"
)

print("Scheduled:", scheduled, "hours")
print("Expected maximum: 1.5 hours")
print("Unscheduled:", unscheduled)

if scheduled <= 1.5 and abs(scheduled - 1.5) < 0.001:
    print("Result: PASS")
else:
    print("Result: FAIL")

print("-" * 50)


# -------------------------------------------------
# SP-02: Large task distributed across multiple days
# -------------------------------------------------

print("\nSP-02: Large task distributed across multiple days")

task = create_task(
    "Large Assignment",
    "Chemistry",
    (today + timedelta(days=6)).strftime("%Y-%m-%d"),
    4
)

study_plan, unscheduled = run_test([task], 2)

scheduled = calculate_task_hours(
    study_plan,
    "Large Assignment"
)

days_used = sum(
    1
    for date in study_plan
    if any(
        title == "Large Assignment"
        for title, subject, hours in study_plan[date]
    )
)

print("Total scheduled:", scheduled, "hours")
print("Number of days used:", days_used)
print("Unscheduled:", unscheduled)

if abs(scheduled - 4) < 0.001 and days_used > 1:
    print("Result: PASS")
else:
    print("Result: FAIL")

print("-" * 50)


# -------------------------------------------------
# SP-03: Two tasks competing for daily availability
# -------------------------------------------------

print("\nSP-03: Two tasks competing for daily availability")

deadline = (
    today + timedelta(days=3)
).strftime("%Y-%m-%d")

task1 = create_task(
    "Physics Assignment",
    "Physics",
    deadline,
    3
)

task2 = create_task(
    "Chemistry Assignment",
    "Chemistry",
    deadline,
    3
)

study_plan, unscheduled = run_test(
    [task1, task2],
    2
)

days_exceeding = []

for date in study_plan:

    daily_total = sum(
        hours
        for title, subject, hours in study_plan[date]
    )

    if daily_total > 2:
        days_exceeding.append(date)

print("Daily availability: 2 hours")
print("Days exceeding availability:", days_exceeding)
print("Unscheduled:", unscheduled)

if len(days_exceeding) == 0:
    print("Result: PASS")
else:
    print("Result: FAIL")

print("-" * 50)


# -------------------------------------------------
# SP-04: Insufficient availability before deadline
# -------------------------------------------------

print("\nSP-04: Insufficient availability before deadline")

task = create_task(
    "Urgent Assignment",
    "Physics",
    today.strftime("%Y-%m-%d"),
    10
)

study_plan, unscheduled = run_test([task], 2)

scheduled = calculate_task_hours
scheduled = calculate_task_hours(
    study_plan,
    "Urgent Assignment"
)

unscheduled_hours = sum(
    item[2]
    for item in unscheduled
    if item[0] == "Urgent Assignment"
)

print("Scheduled:", scheduled, "hours")
print("Expected scheduled: 1.5 hours")
print("Unscheduled:", unscheduled_hours, "hours")
print("Expected unscheduled: 8.5 hours")

if (
    abs(scheduled - 1.5) < 0.001
    and abs(unscheduled_hours - 8.5) < 0.001
):
    print("Result: PASS")
else:
    print("Result: FAIL")

print("-" * 50)