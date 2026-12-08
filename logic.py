from datetime import datetime, timedelta
import math
from database.database import (
    load_tasks,
    load_availability,
    get_subject_level,
    update_task_priority
)

# AI assistance: ChatGPT was used to identify limitations in the original priority calculation and discuss an alternative urgency formula.
#  I selected the final approach and implemented and tested it.
def calculate_priority(deadline, estimated_hours, level):
    """
    Calculates the priority score for a task.

    Higher score = higher priority.
    """

    # Get today's calendar date
    today = datetime.today().date()

    # Convert the deadline string into a date
    due_date = datetime.strptime(
        deadline,
        "%Y-%m-%d"
    ).date()

    # Calculate the number of calendar days remaining
    days_left = (due_date - today).days

    # Assign the subject weight
    if level == "HL":
        weight = 1.5
    else:
        weight = 1.0

    # Calculate the urgency multiplier
    if days_left < 0:
        urgency_multiplier = 2
    else:
        urgency_multiplier = 1 / (days_left + 1)

    # Calculate the final priority score
    priority = (
        float(estimated_hours) * weight * urgency_multiplier
    )

    return round(priority, 2)

def refresh_task_priorities():
    """
    Recalculates and updates the priority of all pending tasks
    using the current date.
    """

    tasks = load_tasks()

    for task in tasks:

        task_id = task["task_id"]
        deadline = task["deadline"]
        hours = task["estimated_hours"]
        completed = task["completed"]
        archived = task["archived"]

        # Only update pending, non-archived tasks
        if completed or archived:
            continue

        try:
            level = get_subject_level(task["subject"])

            new_priority = calculate_priority(deadline, hours, level)
            
            update_task_priority(task_id, new_priority)

        except (ValueError, TypeError):
            continue

# AI assistance: ChatGPT was used to help identify scheduling
# issues and discuss possible improvements to the allocation logic.
# I implemented, adapted and tested the final changes.

def generate_study_plan():
    """
    Generates a study plan for at least the next 3 months,
    extending further if there are tasks with later deadlines.

    Tasks are allocated according to priority, using
    the user's weekly availability.

    Each task is limited to 1.5 hours per day.
    Larger tasks are distributed across multiple days.
    """

    # Refresh priorities using the current date
    refresh_task_priorities()

    # Load availability and tasks
    weekly_hours = get_weekly_hours()
    tasks = load_tasks()

    # -------------------------------------------------
    # Identify pending tasks
    # -------------------------------------------------
    # ChatGPT helped me design a filter that prevents parent tasks from being scheduled alongside their associated milestones.
    # Identify parent tasks that have milestones
    parent_task_ids = {
        task["parent_task_id"]
        for task in tasks
        if task["parent_task_id"] is not None
    }

    pending = []

    for task in tasks:

        completed = task["completed"]
        archived = task["archived"]

        # Exclude parent tasks because their milestones
        # represent the actual work to be scheduled
        if (
            not completed
            and not archived
            and task["task_id"] not in parent_task_ids
        ):
            pending.append(task)

    # -------------------------------------------------
    # Validate tasks and convert deadlines
    # -------------------------------------------------

    today = datetime.today().date()

    valid_tasks = []
    unscheduled = []

    for task in pending:

        task_name = task["title"]
        subject = task["subject"]
        deadline = task["deadline"]

        try:
            deadline_date = datetime.strptime(
                deadline,
                "%Y-%m-%d"
            ).date()

            hours_needed = float(task["estimated_hours"])

            if hours_needed <= 0 or not math.isfinite(hours_needed):
                raise ValueError

            valid_tasks.append(
                (task, deadline_date, hours_needed)
            )

        except (ValueError, TypeError):

            unscheduled.append(
                (task_name, subject, task["estimated_hours"], deadline)
            )

    if not valid_tasks:
        return {}, unscheduled
    # -------------------------------------------------
    # Sort tasks by deadline, then priority
    # -------------------------------------------------

    valid_tasks.sort(
        key=lambda item: (
            item[1],
            -(
                float(item[0]["priority"])
                if item[0]["priority"] is not None
                else 0
            )
        )
    )

    # -------------------------------------------------
    # Determine calendar end date
    # -------------------------------------------------

    latest_deadline = max(
        item[1] for item in valid_tasks
    )

    minimum_end_date = today + timedelta(days=90)

    end_date = max(
        minimum_end_date,
        latest_deadline
    )

    # -------------------------------------------------
    # Generate calendar dates and daily availability
    # -------------------------------------------------

    study_plan = {}
    daily_capacity = {}

    current_date = today

    while current_date <= end_date:

        day_name = current_date.strftime("%A")

        available_hours = weekly_hours.get(
            day_name,
            0
        )

        study_plan[current_date] = []

        daily_capacity[current_date] = available_hours

        current_date += timedelta(days=1)

    # -------------------------------------------------
    # Allocate hours to tasks
    # -------------------------------------------------

    MAX_SESSION_HOURS = 1.5

    for task, deadline_date, hours_needed in valid_tasks:

        task_name = task["title"]
        subject = task["subject"]

        remaining = hours_needed

        # Find available days before the deadline
        eligible_dates = [
            day for day in study_plan
            if day <= deadline_date
            and daily_capacity[day] > 0
        ]

        if not eligible_dates:

            unscheduled.append(
                (
                    task_name,
                    subject,
                    round(remaining, 2),
                    deadline_date.strftime("%Y-%m-%d")
                )
            )

            continue

        # Determine the number of sessions required
        session_count = math.ceil(
            hours_needed / MAX_SESSION_HOURS
        )

        # Each session can last upto 1.5 hours
        session_length = MAX_SESSION_HOURS

        # Use the first 80% of available days as the
        # preferred scheduling period, leaving a buffer
        planning_days = max(
            session_count,
            math.ceil(len(eligible_dates) * 0.8)
        )

        planning_dates = eligible_dates[:planning_days]

        # Select dates spread across the planning period
        if session_count == 1:

            target_indices = [0]

        else:

            target_indices = [
                round(
                    i * (len(planning_dates) - 1)
                    / (session_count - 1)
                )
                for i in range(session_count)
            ]

        scheduled_dates = set()

        # -------------------------------------------------
        # Schedule the initial sessions
        # -------------------------------------------------

        for target_index in target_indices:

            if remaining <= 0:
                break

            candidate_dates = [
                day for day in planning_dates
                if day not in scheduled_dates
                and daily_capacity[day] >= session_length
            ]

            if not candidate_dates:
                break

            # Choose the available date closest to the target
            scheduled_date = min(
                candidate_dates,
                key=lambda day: abs(
                    planning_dates.index(day) - target_index
                )
            )

            hours_today = min(
                session_length,
                MAX_SESSION_HOURS,
                daily_capacity[scheduled_date],
                remaining
            )

            if hours_today > 0:

                study_plan[scheduled_date].append(
                    (
                        task_name,
                        subject,
                        hours_today
                    )
                )

                daily_capacity[scheduled_date] -= hours_today
                remaining -= hours_today

                scheduled_dates.add(scheduled_date)

        # -------------------------------------------------
        # Allocate any remaining hours
        # -------------------------------------------------

        if remaining > 0:
            while remaining >0:
                    progress_made = False
                    for scheduled_date in eligible_dates:
                        if remaining <= 0:
                            break
                        available = daily_capacity[scheduled_date]
                        if available <= 0:
                            continue
                        # Allocate the remaining hours to the available date
                        hours_today = min(
                            MAX_SESSION_HOURS,
                            remaining,
                            available
                        )
                        if hours_today > 0:
                            study_plan[scheduled_date].append(
                                (
                                    task_name,
                                    subject,
                                    hours_today
                                )
                            )
                            daily_capacity[scheduled_date] -= hours_today
                            remaining -= hours_today
                            scheduled_dates.add(scheduled_date)
                            progress_made = True
                        #Stop if no progress is made to avoid infinite loop
                    if not progress_made:
                        break

        # -------------------------------------------------
        # Record unscheduled hours
        # -------------------------------------------------

        if remaining > 0:

            unscheduled.append(
                (
                    task_name,
                    subject,
                    round(remaining, 2),
                    deadline_date.strftime("%Y-%m-%d")
                )
            )
    return study_plan, unscheduled

def get_weekly_hours():
    """
    Returns the user's available study hours
    for each day of the week.
    """

    availability = load_availability()

    weekly_hours = {}

    for day, hours in availability:

        weekly_hours[day] = int(hours)

    return weekly_hours


def get_deadline_status(deadline, completed):

    if completed:
        return "completed"

    today = datetime.today().date()
    deadline = datetime.strptime(deadline, "%Y-%m-%d").date()

    days = (deadline - today).days

    if days < 0:
        return "overdue"

    elif days == 0:
        return "today"

    elif days == 1:
        return "tomorrow"

    elif days <= 3:
        return "soon"

    else:
        return "normal"
# ==========================================
# Priority Label
# ==========================================
def get_priority_label(priority):

    if priority is None:
        return "None"

    elif priority >= 10:
        return "Urgent"

    elif priority >= 8:
        return "Critical"

    elif priority >= 5:
        return "High"

    elif priority >= 2:
        return "Medium"

    else:
        return "Low"
