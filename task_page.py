import tkinter as tk
from tkinter import messagebox
import math
from datetime import datetime

from milestones import generate_milestone_tasks

from database.database import (
    save_task,
    get_subject_level
)

from logic import calculate_priority

from ui import (
    create_page,
    create_card,
    page_title,
    page_subtitle,
    create_label,
    create_entry,
    create_combobox,
    primary_button
)


def show_task_page(parent, subjects):

    page, content = create_page(parent)

    card = create_card(content)

    page_title(
        card,
        "Add New Task"
    )

    page_subtitle(
        card,
        "Plan your next assignment or revision session."
    )

    # -----------------------------
    # Task Title
    # -----------------------------

    create_label(
        card,
        "Task Title"
    )

    title_entry = create_entry(card)

    # -----------------------------
    # Subject
    # -----------------------------

    create_label(
        card,
        "Subject"
    )

    subject_box = create_combobox(
        card,
        subjects
    )

    # -----------------------------
    # Task Type
    # -----------------------------

    create_label(
        card,
        "Task Type"
    )

    task_type = create_combobox(
        card,
        [
            "Homework",
            "Quiz",
            "Test",
            "Revision",
            "IA",
            "EE",
            "CAS",
            "Presentation"
        ]
    )

    # -----------------------------
    # Deadline
    # -----------------------------

    create_label(
        card,
        "Deadline (YYYY-MM-DD)"
    )

    deadline_entry = create_entry(card)

    # -----------------------------
    # Estimated Hours
    # -----------------------------

    create_label(
        card,
        "Estimated Hours"
    )

    hours_entry = create_entry(card)

    # -----------------------------
    # Save
    # -----------------------------

    def save():

        title = title_entry.get().strip()
        subject = subject_box.get().strip()
        task = task_type.get().strip()
        deadline = deadline_entry.get().strip()
        hours_input = hours_entry.get().strip()

        # 1. Check that all fields are completed

        if not all([title, subject, task, deadline, hours_input]):

            messagebox.showerror(
                "Error",
                "Please complete every field."
            )
            return

        # 2. Validate the selected subject

        if subject not in subjects:

            messagebox.showerror(
                "Error",
                "Please select a valid subject."
            )
            return

        # 3. Validate the task type

        valid_task_types = [
            "Homework",
            "Quiz",
            "Test",
            "Revision",
            "IA",
            "EE",
            "CAS",
            "Presentation"
        ]

        if task not in valid_task_types:

            messagebox.showerror(
                "Error",
                "Please select a valid task type."
            )
            return

               # 4. Validate the deadline

        try:

            datetime.strptime(
                deadline,
                "%Y-%m-%d"
            )

        except ValueError:

            messagebox.showerror(
                "Invalid Deadline",
                "Please enter a valid date in YYYY-MM-DD format."
            )
            return

        # 4.1 Warn if the deadline is in the past

        deadline_date = datetime.strptime(
            deadline,
            "%Y-%m-%d"
        ).date()

        if deadline_date < datetime.today().date():

            confirm = messagebox.askyesno(
                "Past Deadline",
                "This deadline is in the past. "
                "The task will be marked as overdue. "
                "Do you want to continue?"
            )

            if not confirm:
                return

        # 5. Validate estimated hours

        try:

            hours = float(hours_input)

            if not math.isfinite(hours) or hours <= 0 or hours > 100:
                 raise ValueError
        except ValueError:

            messagebox.showerror(
                "Invalid Hours",
                "Estimated hours must be between 0 and no more than 100."
            )
            return
        # 6. Calculate priority only after validation

        level = get_subject_level(subject)

        priority = calculate_priority(
            deadline,
            hours,
            level
        )

        # AI assistance: ChatGPT helped me understand how to link milestone records to their parent task using database IDs.
        # I adapted and tested the implementation.
        # 7. Save the main task

        try:

            # Save the parent task and retrieve its ID
            parent_task_id = save_task(
                title,
                subject,
                task,
                deadline,
                hours,
                priority
            )

            # Generate milestone tasks if applicable
            milestones = generate_milestone_tasks(
                title,
                subject,
                task,
                deadline,
                hours,
                level
            )

            # Save each milestone with its parent task ID
            for milestone in milestones:

                save_task(
                    *milestone,
                    parent_task_id=parent_task_id
                )

        except Exception as error:

            messagebox.showerror("Database Error", "The task could not be saved.")

            print("Task saving error:", error)
            return

        messagebox.showinfo("Success", "Task added successfully!")

        # Clear the form

        title_entry.delete(0, tk.END)
        deadline_entry.delete(0, tk.END)
        hours_entry.delete(0, tk.END)

        subject_box.set("")
        task_type.set("")

    primary_button(
        card,
        "Save Task",
        save
    ).pack(
        pady=15
    )

    return page