from datetime import date, timedelta


MILESTONE_TEMPLATES = {

    "IA": [
        "Research",
        "Planning",
        "Data Collection",
        "Analysis",
        "First Draft",
        "Final Review"
    ],

    "EE": [
        "Research",
        "Outline",
        "Writing",
        "Editing",
        "Final Review"
    ],

    "Presentation": [
        "Research",
        "Create Slides",
        "Practice",
        "Final Review"
    ]
}
def generate_milestones(task_type):

    return MILESTONE_TEMPLATES.get(task_type, [])

# AI assistance: ChatGPT helped me redesign milestone date generation to use calendar dates and avoid duplicate dates
# when assignments have short deadlines. I implemented and
# tested the final approach.
def calculate_milestone_dates(deadline, milestone_count):

    today = date.today()

    deadline = date.fromisoformat(deadline)
    total_days = (deadline - today).days

    if total_days <= 0:
        return []
#generate no more milestones than days available
    milestone_count = min(milestone_count, total_days)
    dates = []
    for i in range(milestone_count):
        days_from_today = round(i + 1) * (total_days / milestone_count)
        milestone_date = today + timedelta(days=days_from_today)
        dates.append(milestone_date.strftime("%Y-%m-%d"))
    return dates

from logic import calculate_priority


def generate_milestone_tasks(
    title,
    subject,
    task_type,
    deadline,
    hours,
    level
):

    names = generate_milestones(task_type)

    if len(names) == 0:
        return []

    dates = calculate_milestone_dates(
    deadline,
    len(names)
    )
    # AI assistance: ChatGPT helped identify and correct
    # workload loss when fewer milestones are generated.
    # Stop if no milestone dates are available
    if not dates:
        return []

    # Divide the total workload between the milestones generated
    milestone_hours = float(hours) / len(dates)

    tasks = []

    for name, date in zip(names, dates):

        priority = calculate_priority(
            date,
            milestone_hours,
            level
        )

        tasks.append(
            (
                f"{title} - {name}",
                subject,
                "Milestone",
                date,
                round(milestone_hours, 1),
                priority
            )
        )

    return tasks
