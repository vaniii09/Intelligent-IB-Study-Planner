import tkinter as tk

from scrollable_frame import ScrollableFrame
from logic import generate_study_plan, get_deadline_status
from theme import *
from datetime import timedelta

def format_hours(hours):

    total_minutes = round(float(hours) * 60)

    whole_hours, minutes = divmod(total_minutes, 60)

    parts = []

    if whole_hours > 0:
        unit = "hr" if whole_hours == 1 else "hrs"
        parts.append(f"{whole_hours}{unit}")

    if minutes > 0:
        parts.append(f"{minutes}mins")

    if not parts:
        return "0mins"

    return " ".join(parts)

def show_study_planner(parent):

    # =========================================
    # Main container
    # =========================================

    container = ScrollableFrame(parent)
    frame = container.scrollable_frame
    frame.configure(bg=BACKGROUND)

    if hasattr(container, "canvas"):
        container.canvas.configure(
            bg=BACKGROUND,
            highlightthickness=0
        )

    # =========================================
    # Page header
    # =========================================

    header = tk.Frame(frame, bg=BACKGROUND)
    header.pack(fill="x", padx=35, pady=(30, 20))

    tk.Label(
        header,
        text="YOUR STUDY TIMELINE",
        font=("Arial", 9, "bold"),
        bg=BACKGROUND,
        fg=PRIMARY
    ).pack(anchor="w", pady=(0, 8))

    tk.Label(
        header,
        text="Study Plan",
        font=FONT_TITLE,
        bg=BACKGROUND,
        fg=TEXT
    ).pack(anchor="w")

    tk.Label(
        header,
        text=(
            "A personalised study schedule based on your deadlines, "
            "priorities and weekly availability."
        ),
        font=FONT_NORMAL,
        bg=BACKGROUND,
        fg=MUTED,
        wraplength=750,
        justify="left"
    ).pack(anchor="w", pady=(7, 0))

    # =========================================
    # Generate study plan
    # =========================================

    study_plan, unscheduled = generate_study_plan()

    # separating overdue tasks from other unscheduled tasks

    overdue_tasks = []
    other_unscheduled = []

    for task in unscheduled:

        task_name, subject, remaining, deadline = task

        if get_deadline_status(deadline, False) == "overdue":
            overdue_tasks.append(task)

        else:
            other_unscheduled.append(task)

    # =========================================
    # Main content card
    # =========================================

    main_card = tk.Frame(
        frame,
        bg=SURFACE,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    main_card.pack(
        fill="x",
        padx=35,
        pady=(0, 30)
    )

    content = tk.Frame(main_card, bg=SURFACE)
    content.pack(fill="x", padx=25, pady=25)

    # =========================================
    # Plan overview
    # =========================================

    total_sessions = sum(
        len(sessions)
        for sessions in study_plan.values()
    )

    total_hours = sum(
        hours
        for sessions in study_plan.values()
        for _, _, hours in sessions
    )

    overview = tk.Frame(content, bg=SURFACE)
    overview.pack(fill="x", pady=(0, 25))

    overview.grid_columnconfigure(0, weight=1)
    overview.grid_columnconfigure(1, weight=1)
    overview.grid_columnconfigure(2, weight=1)

    overview_items = [
        ("STUDY DAYS", str(sum(
            1 for sessions in study_plan.values() if sessions
        )), SUBJECT_GREEN),

        ("STUDY SESSIONS", str(total_sessions), SUBJECT_BLUE),

        ("PLANNED HOURS", format_hours(total_hours), SUBJECT_PURPLE)
    ]

    for col, (label, value, colour) in enumerate(overview_items):

        card = tk.Frame(
            overview,
            bg=colour,
            padx=16,
            pady=15
        )

        card.grid(
            row=0,
            column=col,
            sticky="nsew",
            padx=(0 if col == 0 else 6, 6 if col < 2 else 0)
        )

        tk.Label(
            card,
            text=label,
            font=("Arial", 8, "bold"),
            bg=colour,
            fg=MUTED
        ).pack(anchor="w")

        tk.Label(
            card,
            text=value,
            font=("Arial", 20, "bold"),
            bg=colour,
            fg=TEXT
        ).pack(anchor="w", pady=(5, 0))

    # =========================================
    # Unscheduled work warning
    # =========================================


    if overdue_tasks or other_unscheduled:

        warning_card = tk.Frame(
            content,
            bg="#FFF7E8",
            highlightbackground="#E8D5AE",
            highlightthickness=1,
            padx=18,
            pady=16
        )

        warning_card.pack(fill="x", pady=(0, 25))

        tk.Label(
            warning_card,
            text="⚠  Work that needs your attention",
            font=FONT_SUBHEADING,
            bg="#FFF7E8",
            fg="#9A641D"
        ).pack(anchor="w")

        # AI assistance: ChatGPT helped identify the issue with overdue
        # tasks being displayed as unscheduled tasks and discuss a solution.
        # I implemented and tested the final changes.
        # Overdue tasks

        if overdue_tasks:

            tk.Label(
                warning_card,
                text="Overdue — reschedule or mark done",
                font=("Arial", 10, "bold"),
                bg="#FFF7E8",
                fg="#B74735"
            ).pack(anchor="w", pady=(12, 5))

            for task_name, subject, remaining, deadline in overdue_tasks:

                tk.Label(
                    warning_card,
                    text=(
                        f"•  {task_name} · {subject}\n"
                        f"    {format_hours(remaining)} remaining  ·  "
                        f"Due {deadline}"
                    ),
                    font=FONT_SMALL,
                    bg="#FFF7E8",
                    fg=TEXT,
                    justify="left",
                    wraplength=700
                ).pack(anchor="w", pady=4)

        # Other unscheduled tasks

        if other_unscheduled:

            tk.Label(
                warning_card,
                text="Insufficient available study time",
                font=("Arial", 10, "bold"),
                bg="#FFF7E8",
                fg="#9A641D"
            ).pack(anchor="w", pady=(12, 5))

            tk.Label(
                warning_card,
                text=(
                    "There may not be enough available study time "
                    "to complete the following tasks before their deadlines."
                ),
                font=FONT_NORMAL,
                bg="#FFF7E8",
                fg=TEXT,
                wraplength=700,
                justify="left"
            ).pack(anchor="w", pady=(0, 8))

            for task_name, subject, remaining, deadline in other_unscheduled:

                tk.Label(
                    warning_card,
                    text=(
                        f"•  {task_name} · {subject}\n"
                        f"    {format_hours(remaining)} remaining  ·  "
                        f"Due {deadline}"
                    ),
                    font=FONT_SMALL,
                    bg="#FFF7E8",
                    fg="#9A641D",
                    justify="left",
                    wraplength=700
                ).pack(anchor="w", pady=4)

    # =========================================
    # Weekly schedule heading
    # =========================================

    section_header = tk.Frame(content, bg=SURFACE)
    section_header.pack(fill="x", pady=(0, 12))

    tk.Label(
        section_header,
        text="Your study schedule",
        font=FONT_SUBHEADING,
        bg=SURFACE,
        fg=TEXT
    ).pack(side="left")

    tk.Label(
        section_header,
        text="GENERATED PLAN",
        font=("Arial", 8, "bold"),
        bg=SURFACE,
        fg=MUTED
    ).pack(side="right")

    # =========================================
    # Weekly calendar
    # =========================================

    if not study_plan:

        empty_state = tk.Frame(
            content,
            bg=BACKGROUND,
            padx=20,
            pady=30
        )

        empty_state.pack(fill="x")

        tk.Label(
            empty_state,
            text="No study plan available yet",
            font=FONT_SUBHEADING,
            bg=BACKGROUND,
            fg=TEXT
        ).pack()

        tk.Label(
            empty_state,
            text=(
                "Add tasks and set your weekly availability "
                "to generate a study schedule."
            ),
            font=FONT_NORMAL,
            bg=BACKGROUND,
            fg=MUTED,
            wraplength=600,
            justify="center"
        ).pack(pady=(8, 0))

    else:

        # Find the first and last dates in the plan

        first_date = min(study_plan.keys())
        last_date = max(study_plan.keys())

        first_week = first_date - timedelta(
            days=first_date.weekday()
        )

        last_week = last_date - timedelta(
            days=last_date.weekday()
        )

        # Store the currently displayed week

        calendar_state = {
            "week": first_week
        }

        # Assign consistent colours to subjects

        subject_palette = [
            SUBJECT_BLUE,
            SUBJECT_GREEN,
            SUBJECT_PURPLE,
            SUBJECT_YELLOW,
            SUBJECT_PINK,
            SUBJECT_ORANGE
        ]

        subject_colours = {}

        for sessions in study_plan.values():

            for _, subject, _ in sessions:

                if subject not in subject_colours:

                    subject_colours[subject] = subject_palette[
                        len(subject_colours) % len(subject_palette)
                    ]

        # Calendar heading

        calendar_navigation = tk.Frame(
            content,
            bg=SURFACE
        )

        calendar_navigation.pack(
            fill="x",
            pady=(0, 15)
        )

        # Previous week button

        previous_button = tk.Button(
            calendar_navigation,
            text="‹ Previous",
            font=FONT_NORMAL,
            bg=BACKGROUND,
            fg=TEXT,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )

        previous_button.pack(side="left")

        # Current week label

        week_label = tk.Label(
            calendar_navigation,
            font=("Arial", 11, "bold"),
            bg=SURFACE,
            fg=TEXT
        )

        week_label.pack(side="left", expand=True)

        # Next week button

        next_button = tk.Button(
            calendar_navigation,
            text="Next ›",
            font=FONT_NORMAL,
            bg=BACKGROUND,
            fg=TEXT,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2"
        )

        next_button.pack(side="right")

        # Calendar grid container

        calendar_frame = tk.Frame(
            content,
            bg=SURFACE
        )

        calendar_frame.pack(fill="x")

        for col in range(7):

            calendar_frame.grid_columnconfigure(
                col,
                weight=1,
                uniform="calendar"
            )

        # =====================================
        # Render the selected week
        # =====================================

        def render_calendar():

            for widget in calendar_frame.winfo_children():
                widget.destroy()

            week_start = calendar_state["week"]

            week_end = week_start + timedelta(days=6)

            week_label.config(
                text=(
                    f"{week_start.strftime('%d %b')} "
                    f"– {week_end.strftime('%d %b %Y')}"
                )
            )

            # Enable or disable navigation

            previous_button.config(
                state=(
                    "disabled"
                    if week_start <= first_week
                    else "normal"
                )
            )

            next_button.config(
                state=(
                    "disabled"
                    if week_start >= last_week
                    else "normal"
                )
            )

            # Create seven day columns

            for col in range(7):

                current_date = week_start + timedelta(days=col)

                sessions = study_plan.get(current_date)

                day_cell = tk.Frame(
                    calendar_frame,
                    bg=BACKGROUND,
                    highlightbackground=BORDER,
                    highlightthickness=1
                )

                day_cell.grid(
                    row=0,
                    column=col,
                    sticky="nsew",
                    padx=2,
                    pady=2
                )

                # Day heading

                day_heading = tk.Frame(
                    day_cell,
                    bg=BACKGROUND
                )

                day_heading.pack(
                    fill="x",
                    padx=5,
                    pady=(10, 7)
                )

                tk.Label(
                    day_heading,
                    text=current_date.strftime("%a").upper(),
                    font=("Arial", 8, "bold"),
                    bg=BACKGROUND,
                    fg=MUTED
                ).pack()

                tk.Label(
                    day_heading,
                    text=current_date.strftime("%d"),
                    font=("Arial", 16, "bold"),
                    bg=BACKGROUND,
                    fg=TEXT
                ).pack()

                # Show sessions

                if sessions:

                    for task_name, subject, hours in sessions:

                        colour = subject_colours.get(
                            subject,
                            SUBJECT_BLUE
                        )

                        session_card = tk.Frame(
                            day_cell,
                            bg=colour,
                            padx=5,
                            pady=7
                        )

                        session_card.pack(
                            fill="x",
                            padx=4,
                            pady=3
                        )

                        tk.Label(
                            session_card,
                            text=task_name,
                            font=("Arial", 8, "bold"),
                            bg=colour,
                            fg=TEXT,
                            wraplength=95,
                            justify="left"
                        ).pack(anchor="w")

                        tk.Label(
                            session_card,
                            text=subject,
                            font=("Arial", 7),
                            bg=colour,
                            fg=TEXT,
                            wraplength=95,
                            justify="left"
                        ).pack(anchor="w", pady=(4, 0))

                        tk.Label(
                            session_card,
                            text=format_hours(hours),
                            font=("Arial", 8, "bold"),
                            bg=colour,
                            fg=PRIMARY
                        ).pack(anchor="w", pady=(4, 0))

                # Empty days within the planning period

                elif sessions is not None:

                    tk.Label(
                        day_cell,
                        text="Free day",
                        font=("Arial", 8, "italic"),
                        bg=BACKGROUND,
                        fg=MUTED,
                        wraplength=90
                    ).pack(
                        padx=4,
                        pady=15
                    )

                # Dates outside the planning period

                else:

                    tk.Label(
                        day_cell,
                        text="—",
                        font=FONT_SMALL,
                        bg=BACKGROUND,
                        fg=MUTED
                    ).pack(pady=15)

        # =====================================
        # Navigation commands
        # =====================================

        def previous_week():

            calendar_state["week"] -= timedelta(days=7)

            render_calendar()

        def next_week():

            calendar_state["week"] += timedelta(days=7)

            render_calendar()

        previous_button.config(
            command=previous_week
        )

        next_button.config(
            command=next_week
        )

        render_calendar()

    # =========================================
    # Footer note
    # =========================================

    footer = tk.Frame(frame, bg=BACKGROUND)
    footer.pack(fill="x", padx=35, pady=(0, 25))

    tk.Label(
        footer,
        text=(
            "Tip: Keep your availability realistic and update your tasks "
            "as your deadlines change."
        ),
        font=FONT_SMALL,
        bg=BACKGROUND,
        fg=MUTED,
        wraplength=750,
        justify="left"
    ).pack(anchor="w")

    return container