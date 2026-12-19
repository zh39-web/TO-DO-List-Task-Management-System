
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# ==========================================
# 1. DATABASE CONNECTION
# ==========================================

conn = sqlite3.connect("todo.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT,
    priority TEXT,
    status TEXT DEFAULT 'Pending'
)
""")

conn.commit()


# ==========================================
# 2. CLEAR INPUT FIELDS
# ==========================================

def clear_fields():
    title_entry.delete(0, tk.END)
    description_entry.delete("1.0", tk.END)
    date_entry.delete(0, tk.END)
    priority_box.set("Medium")


# ==========================================
# 3. DISPLAY ALL TASKS
# ==========================================

def show_tasks():

    for item in task_table.get_children():
        task_table.delete(item)

    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
    records = cursor.fetchall()

    for row in records:
        task_table.insert("", tk.END, values=row)


# ==========================================
# 4. ADD NEW TASK
# ==========================================

def add_task():

    title = title_entry.get().strip()
    description = description_entry.get("1.0", tk.END).strip()
    due_date = date_entry.get().strip()
    priority = priority_box.get()

    if title == "":
        messagebox.showwarning("Warning", "Please enter task title!")
        return

    if due_date:
        try:
            datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Please enter date in YYYY-MM-DD format!"
            )
            return

    cursor.execute("""
        INSERT INTO tasks
        (title, description, due_date, priority, status)
        VALUES (?, ?, ?, ?, ?)
    """, (title, description, due_date, priority, "Pending"))

    conn.commit()

    clear_fields()
    show_tasks()

    messagebox.showinfo("Success", "Task added successfully!")


# ==========================================
# 5. SELECT TASK
# ==========================================

def select_task(event):

    selected = task_table.selection()

    if selected:

        values = task_table.item(selected[0], "values")

        title_entry.delete(0, tk.END)
        title_entry.insert(0, values[1])

        description_entry.delete("1.0", tk.END)
        description_entry.insert("1.0", values[2])

        date_entry.delete(0, tk.END)
        date_entry.insert(0, values[3])

        priority_box.set(values[4])


# ==========================================
# 6. UPDATE TASK
# ==========================================

def update_task():

    selected = task_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Please select a task!")
        return

    task_id = task_table.item(selected[0], "values")[0]

    title = title_entry.get().strip()
    description = description_entry.get("1.0", tk.END).strip()
    due_date = date_entry.get().strip()
    priority = priority_box.get()

    if title == "":
        messagebox.showwarning("Warning", "Task title cannot be empty!")
        return

    if due_date:
        try:
            datetime.strptime(due_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid Date",
                "Use YYYY-MM-DD format!"
            )
            return

    cursor.execute("""
        UPDATE tasks
        SET title = ?, description = ?, due_date = ?, priority = ?
        WHERE id = ?
    """, (title, description, due_date, priority, task_id))

    conn.commit()

    clear_fields()
    show_tasks()

    messagebox.showinfo("Success", "Task updated successfully!")


# ==========================================
# 7. DELETE TASK
# ==========================================

def delete_task():

    selected = task_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Please select a task!")
        return

    task_id = task_table.item(selected[0], "values")[0]

    answer = messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this task?"
    )

    if answer:

        cursor.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

        conn.commit()

        clear_fields()
        show_tasks()

        messagebox.showinfo("Success", "Task deleted successfully!")


# ==========================================
# 8. MARK TASK AS COMPLETED
# ==========================================

def complete_task():

    selected = task_table.selection()

    if not selected:
        messagebox.showwarning("Warning", "Please select a task!")
        return

    task_id = task_table.item(selected[0], "values")[0]

    cursor.execute(
        "UPDATE tasks SET status = ? WHERE id = ?",
        ("Completed", task_id)
    )

    conn.commit()
    show_tasks()

    messagebox.showinfo("Success", "Task marked as completed!")


# ==========================================
# 9. SEARCH TASK
# ==========================================

def search_task():

    keyword = search_entry.get().strip()

    for item in task_table.get_children():
        task_table.delete(item)

    cursor.execute("""
        SELECT * FROM tasks
        WHERE title LIKE ?
        ORDER BY id DESC
    """, ("%" + keyword + "%",))

    records = cursor.fetchall()

    for row in records:
        task_table.insert("", tk.END, values=row)


# ==========================================
# 10. MAIN WINDOW
# ==========================================

root = tk.Tk()

root.title("To-Do List / Task Management System")
root.geometry("950x700")
root.configure(bg="#EAF2F8")
root.resizable(True, True)


# ==========================================
# 11. HEADING
# ==========================================

heading = tk.Label(
    root,
    text="TO-DO LIST / TASK MANAGEMENT SYSTEM",
    font=("Arial", 20, "bold"),
    bg="#154360",
    fg="white",
    pady=15
)

heading.pack(fill=tk.X)


# ==========================================
# 12. TASK INPUT FORM
# ==========================================

input_frame = tk.LabelFrame(
    root,
    text="Task Details",
    font=("Arial", 12, "bold"),
    bg="#EAF2F8",
    padx=15,
    pady=10
)

input_frame.pack(padx=20, pady=15, fill=tk.X)


# Task title

tk.Label(
    input_frame,
    text="Task Title:",
    bg="#EAF2F8",
    font=("Arial", 11)
).grid(row=0, column=0, sticky="w", pady=7)

title_entry = tk.Entry(input_frame, width=45, font=("Arial", 11))
title_entry.grid(row=0, column=1, padx=10, pady=7)


# Task description

tk.Label(
    input_frame,
    text="Description:",
    bg="#EAF2F8",
    font=("Arial", 11)
).grid(row=1, column=0, sticky="w", pady=7)

description_entry = tk.Text(input_frame, width=45, height=3)
description_entry.grid(row=1, column=1, padx=10, pady=7)


# Due date

tk.Label(
    input_frame,
    text="Due Date:",
    bg="#EAF2F8",
    font=("Arial", 11)
).grid(row=2, column=0, sticky="w", pady=7)

date_entry = tk.Entry(input_frame, width=45, font=("Arial", 11))
date_entry.grid(row=2, column=1, padx=10, pady=7)

tk.Label(
    input_frame,
    text="Format: YYYY-MM-DD",
    bg="#EAF2F8",
    fg="gray"
).grid(row=2, column=2, padx=5)


# Priority

tk.Label(
    input_frame,
    text="Priority:",
    bg="#EAF2F8",
    font=("Arial", 11)
).grid(row=3, column=0, sticky="w", pady=7)

priority_box = ttk.Combobox(
    input_frame,
    values=["High", "Medium", "Low"],
    state="readonly",
    width=42
)

priority_box.grid(row=3, column=1, padx=10, pady=7)
priority_box.set("Medium")


# ==========================================
# 13. BUTTONS
# ==========================================

button_frame = tk.Frame(root, bg="#EAF2F8")
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="Add Task",
    width=13,
    bg="#2874A6",
    fg="white",
    command=add_task
).grid(row=0, column=0, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Update Task",
    width=13,
    bg="#D68910",
    fg="white",
    command=update_task
).grid(row=0, column=1, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Delete Task",
    width=13,
    bg="#C0392B",
    fg="white",
    command=delete_task
).grid(row=0, column=2, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Complete Task",
    width=13,
    bg="#239B56",
    fg="white",
    command=complete_task
).grid(row=0, column=3, padx=5, pady=5)

tk.Button(
    button_frame,
    text="Clear Fields",
    width=13,
    command=clear_fields
).grid(row=0, column=4, padx=5, pady=5)


# ==========================================
# 14. SEARCH SECTION
# ==========================================

search_frame = tk.Frame(root, bg="#EAF2F8")
search_frame.pack(pady=10)

tk.Label(
    search_frame,
    text="Search Task:",
    font=("Arial", 11, "bold"),
    bg="#EAF2F8"
).pack(side=tk.LEFT, padx=5)

search_entry = tk.Entry(search_frame, width=30)
search_entry.pack(side=tk.LEFT, padx=5)

tk.Button(
    search_frame,
    text="Search",
    command=search_task,
    bg="#154360",
    fg="white"
).pack(side=tk.LEFT, padx=5)

tk.Button(
    search_frame,
    text="Show All",
    command=show_tasks
).pack(side=tk.LEFT, padx=5)


# ==========================================
# 15. TASK TABLE
# ==========================================

table_frame = tk.Frame(root)
table_frame.pack(padx=20, pady=15, fill=tk.BOTH, expand=True)

columns = (
    "ID",
    "Title",
    "Description",
    "Due Date",
    "Priority",
    "Status"
)

task_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=12
)

for col in columns:
    task_table.heading(col, text=col)

task_table.column("ID", width=45, anchor="center")
task_table.column("Title", width=170)
task_table.column("Description", width=200)
task_table.column("Due Date", width=110, anchor="center")
task_table.column("Priority", width=90, anchor="center")
task_table.column("Status", width=100, anchor="center")

task_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)


# Scrollbar

scrollbar = ttk.Scrollbar(
    table_frame,
    orient=tk.VERTICAL,
    command=task_table.yview
)

scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

task_table.configure(yscrollcommand=scrollbar.set)


# Select task event

task_table.bind("<<TreeviewSelect>>", select_task)


# ==========================================
# 16. START APPLICATION
# ==========================================

show_tasks()

root.mainloop()

conn.close()
