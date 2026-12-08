import tkinter as tk
from tkinter import ttk, messagebox

import math
from datetime import datetime
from database.database import (
    get_task,
    load_subjects,
    update_task,
    get_subject_level
)

from logic import calculate_priority


def show_edit_task(parent, task_id, refresh_callback):

    task = get_task(task_id)

    if task is None:
        messagebox.showerror(
            "Error",
            "Task not found."
        )
        return

    # Access database records using column names
    old_title = task["title"]
    old_subject = task["subject"]
    old_task_type = task["task_type"]
    old_deadline = task["deadline"]
    old_hours = task["estimated_hours"]

    window = tk.Toplevel(parent)
    window.title("Edit Task")
    window.geometry("450x500")
    window.configure(bg="white")

    # -------------------------
    # Title
    # -------------------------

    tk.Label(
        window,
        text="Edit Task",
        font=("Arial", 20, "bold"),
        bg="white"
    ).pack(pady=15)

    # -------------------------
    # Task Title
    # -------------------------

    tk.Label(
        window,
        text="Task Title",
        bg="white"
    ).pack()

    title_entry = tk.Entry(
        window,
        width=35
    )

    title_entry.pack(pady=5)
    title_entry.insert(0, old_title)

    # -------------------------
    # Subject
    # -------------------------

    tk.Label(
        window,
        text="Subject",
        bg="white"
    ).pack()

    subjects = [subject for subject, level in load_subjects()]

    subject_box = ttk.Combobox(
        window,
        values=subjects,
        state="readonly",
        width=32
    )

    subject_box.pack(pady=5)
    subject_box.set(old_subject)

    # -------------------------
    # Task Type
    # -------------------------

    tk.Label(
        window,
        text="Task Type",
        bg="white"
    ).pack()

    task_box = ttk.Combobox(
        window,
        values=[
            "Homework",
            "Test",
            "Quiz",
            "Revision",
            "IA",
            "EE",
            "CAS",
            "Presentation"
        ],
        state="readonly",
        width=32
    )

    task_box.pack(pady=5)
    task_box.set(old_task_type)

    # -------------------------
    # Deadline
    # -------------------------

    tk.Label(
        window,
        text="Deadline (YYYY-MM-DD)",
        bg="white"
    ).pack()

    deadline_entry = tk.Entry(
        window,
        width=35
    )

    deadline_entry.pack(pady=5)
    deadline_entry.insert(0, old_deadline)

    # -------------------------
    # Estimated Hours
    # -------------------------

    tk.Label(
        window,
        text="Estimated Hours",
        bg="white"
    ).pack()

    hours_entry = tk.Entry(
        window,
        width=20
    )

    hours_entry.pack(pady=5)
    hours_entry.insert(0, str(old_hours))

    # -------------------------
    # Save Changes
    # -------------------------

    def save_changes():

        title = title_entry.get().strip()
        subject = subject_box.get().strip()
        task_type = task_box.get().strip()
        deadline = deadline_entry.get().strip()
        hours_input = hours_entry.get().strip()

        # 1. Check that all fields are completed

        if not all([title, subject, task_type, deadline, hours_input]):

            messagebox.showerror(
                "Error",
                "Please complete every field."
            )
            return

        # 2. Validate subject

        if subject not in subjects:

            messagebox.showerror(
                "Error",
                "Please select a valid subject."
            )
            return

        # 3. Validate deadline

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

        # 4. Validate estimated hours

        try:

            hours = float(hours_input)

            if not math.isfinite(hours) or hours <= 0 or hours > 100:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Hours",
                "Estimated hours must be greater than 0 and no more than 100."
            )
            return

        # 5. Calculate updated priority

        level = get_subject_level(subject)

        priority = calculate_priority(
            deadline,
            hours,
            level
        )

        # 6. Update database

        try:

            update_task(
                task_id,
                title,
                subject,
                task_type,
                deadline,
                hours,
                priority
            )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                "The task could not be updated."
            )

            print("Task update error:", error)
            return

        # 7. Confirm successful update

        messagebox.showinfo(
            "Success",
            "Task updated successfully!"
        )

        window.destroy()

        refresh_callback()

    save_button = tk.Button(
        window,
        text="Save Changes",
        command=save_changes,
        width=20
    )

    save_button.pack(pady=20)