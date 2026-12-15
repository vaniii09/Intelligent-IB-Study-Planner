import logic
import pytest
from datetime import datetime, timedelta


# -------------------------------------------------
# Helper function: Create a test task
# -------------------------------------------------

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


# -------------------------------------------------
# Helper function: Run the scheduler with test data
# -------------------------------------------------

def run_test(monkeypatch, tasks, daily_hours):

    # Prevent the scheduler from changing real task priorities
    monkeypatch.setattr(
        logic,
        "refresh_task_priorities",
        lambda: None
    )

    # Replace database task loading with our test tasks
    monkeypatch.setattr(
        logic,
        "load_tasks",
        lambda: tasks
    )

    # Give every weekday the specified availability
    monkeypatch.setattr(
        logic,
        "get_weekly_hours",
        lambda: {
            day: daily_hours
            for day in [
                "Monday", "Tuesday", "Wednesday",
                "Thursday", "Friday", "Saturday", "Sunday"
            ]
        }
    )

    return logic.generate_study_plan()


# -------------------------------------------------
# Helper function: Calculate total scheduled hours
# -------------------------------------------------

def calculate_scheduled_hours(study_plan):

    return sum(
        hours
        for date in study_plan
        for title, subject, hours in study_plan[date]
    )


# -------------------------------------------------
# Helper function: Calculate hours for one task
# -------------------------------------------------

def calculate_task_hours(study_plan, task_name):

    return sum(
        hours
        for date in study_plan
        for title, subject, hours in study_plan[date]
        if title == task_name
    )


# -------------------------------------------------
# Helper function: Calculate unallocated hours
# -------------------------------------------------

def calculate_unscheduled_hours(unscheduled, task_name):

    return sum(
        float(hours)
        for title, subject, hours, deadline in unscheduled
        if title == task_name
    )


# -------------------------------------------------
# SP-01: Task due today can use multiple sessions
# -------------------------------------------------

def test_task_due_today_can_use_multiple_sessions(monkeypatch):

    today = datetime.today().date()

    task = create_task(
        "Maths Homework",
        "Maths",
        today.strftime("%Y-%m-%d"),
        2
    )

    study_plan, unscheduled = run_test(
        monkeypatch,
        [task],
        2
    )

    scheduled = calculate_task_hours(
        study_plan,
        "Maths Homework"
    )

    assert scheduled == pytest.approx(2)
    assert calculate_unscheduled_hours(
        unscheduled,
        "Maths Homework"
    ) == pytest.approx(0)

    sessions = [
        hours
        for date in study_plan
        for title, subject, hours in study_plan[date]
        if title == "Maths Homework"
    ]

    assert len(sessions) == 2
    assert all(0 < hours <= 1.5 for hours in sessions)


# -------------------------------------------------
# SP-02: Large assignment is distributed across days
# -------------------------------------------------

def test_large_task_is_distributed_across_days(monkeypatch):

    today = datetime.today().date()

    task = create_task(
        "Physics Assignment",
        "Physics",
        (today + timedelta(days=6)).strftime("%Y-%m-%d"),
        4
    )

    study_plan, unscheduled = run_test(
        monkeypatch,
        [task],
        2
    )

    scheduled = calculate_task_hours(
        study_plan,
        "Physics Assignment"
    )

    scheduled_dates = {
        date
        for date in study_plan
        if any(
            title == "Physics Assignment"
            for title, subject, hours in study_plan[date]
        )
    }

    assert scheduled == pytest.approx(4)
    assert len(scheduled_dates) > 1
    assert calculate_unscheduled_hours(
        unscheduled,
        "Physics Assignment"
    ) == pytest.approx(0)


# -------------------------------------------------
# SP-03: Daily allocation never exceeds availability
# -------------------------------------------------

def test_daily_allocation_never_exceeds_availability(monkeypatch):

    today = datetime.today().date()

    tasks = [
        create_task(
            "Physics Homework",
            "Physics",
            (today + timedelta(days=3)).strftime("%Y-%m-%d"),
            3,
            8
        ),
        create_task(
            "Chemistry Homework",
            "Chemistry",
            (today + timedelta(days=3)).strftime("%Y-%m-%d"),
            3,
            7
        )
    ]

    study_plan, unscheduled = run_test(
        monkeypatch,
        tasks,
        2
    )

    for date, sessions in study_plan.items():

        daily_total = sum(
            hours
            for title, subject, hours in sessions
        )

        assert daily_total <= 2


# -------------------------------------------------
# SP-04: Insufficient availability records remaining work
# -------------------------------------------------

def test_insufficient_availability_records_unscheduled_hours(monkeypatch):

    today = datetime.today().date()

    task = create_task(
        "Large Physics Assignment",
        "Physics",
        today.strftime("%Y-%m-%d"),
        10
    )

    study_plan, unscheduled = run_test(
        monkeypatch,
        [task],
        2
    )

    scheduled = calculate_task_hours(
        study_plan,
        "Large Physics Assignment"
    )

    remaining = calculate_unscheduled_hours(
        unscheduled,
        "Large Physics Assignment"
    )

    assert scheduled == pytest.approx(2)
    assert remaining == pytest.approx(8)


# -------------------------------------------------
# SP-05: No individual session exceeds 1.5 hours
# -------------------------------------------------

def test_no_individual_session_exceeds_limit(monkeypatch):

    today = datetime.today().date()

    task = create_task(
        "Physics Homework",
        "Physics",
        (today + timedelta(days=3)).strftime("%Y-%m-%d"),
        3
    )

    study_plan, unscheduled = run_test(
        monkeypatch,
        [task],
        4
    )

    session_lengths = [
        hours
        for date in study_plan
        for title, subject, hours in study_plan[date]
        if title == "Physics Homework"
    ]

    assert session_lengths
    assert sum(session_lengths) == pytest.approx(3)
    assert all(0 < hours <= 1.5 for hours in session_lengths)
    # -------------------------------------------------
# SP-06: Tasks are never scheduled after deadlines
# -------------------------------------------------

def test_tasks_are_never_scheduled_after_deadline(monkeypatch):

    today = datetime.today().date()
    deadline = today + timedelta(days=2)

    task = create_task(
        "Chemistry Assignment",
        "Chemistry",
        deadline.strftime("%Y-%m-%d"),
        4
    )

    study_plan, unscheduled = run_test(
        monkeypatch,
        [task],
        2
    )

    scheduled_dates = [
        date
        for date, sessions in study_plan.items()
        for title, subject, hours in sessions
        if title == "Chemistry Assignment"
    ]

    assert scheduled_dates
    assert all(date <= deadline for date in scheduled_dates)