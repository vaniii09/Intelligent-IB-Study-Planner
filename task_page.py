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

        # 5. Validate estimated hours

        try:

            hours = float(hours_input)

            if not math.isfinite(hours) or hours <= 0:

                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Hours",
                "Estimated hours must be a positive number."
            )
            return

        # 6. Calculate priority only after validation

        level = get_subject_level(subject)

        priority = calculate_priority(
            deadline,
            hours,
            level
        )

        # 7. Save the main task

        try:

            save_task(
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

            for milestone in milestones:

                save_task(*milestone)

        except Exception as error:

            messagebox.showerror("Database Error","The task could not be saved.")

            print("Task saving error:", error)
            return

        messagebox.showinfo("Success","Task added successfully!")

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