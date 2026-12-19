
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
from database import Database

class TickTimeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TickTime - Task Manager")
        self.root.geometry("1250x780")
        self.root.minsize(950, 600)

        self.db = Database()
        self.selected_id = None

        self.colors = {
            "navy": "#172554",
            "blue": "#2563EB",
            "green": "#16A34A",
            "red": "#DC2626",
            "purple": "#7C3AED",
            "orange": "#D97706",
            "bg": "#F3F6FB",
            "white": "#FFFFFF",
            "text": "#1E293B",
            "muted": "#64748B",
            "border": "#E2E8F0"
        }

        self.setup_style()
        self.create_widgets()
        self.refresh_tasks()
        self.update_clock()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_style(self):
        c = self.colors
        self.root.configure(bg=c["bg"])

        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background=c["bg"])
        style.configure("TLabel", background=c["bg"], foreground=c["text"], font=("Arial", 10))
        style.configure("Header.TFrame", background=c["navy"])
        style.configure("HeaderTitle.TLabel", background=c["navy"], foreground="white", font=("Arial", 25, "bold"))
        style.configure("HeaderSubtitle.TLabel", background=c["navy"], foreground="#BFDBFE", font=("Arial", 10))
        style.configure("HeaderClock.TLabel", background=c["navy"], foreground="white", font=("Arial", 10, "bold"))
        style.configure("TLabelframe", background="white", bordercolor=c["border"], relief="solid")
        style.configure("TLabelframe.Label", background="white", foreground=c["navy"], font=("Arial", 11, "bold"))
        style.configure("TButton", font=("Arial", 10, "bold"), padding=7, borderwidth=0)

        buttons = {
            "Add.TButton": (c["green"], "#15803D"),
            "Update.TButton": (c["blue"], "#1D4ED8"),
            "Delete.TButton": (c["red"], "#B91C1C"),
            "Complete.TButton": (c["purple"], "#6D28D9")
        }

        for name, (bg, hover) in buttons.items():
            style.configure(name, background=bg, foreground="white")
            style.map(name, background=[("active", hover)])

        style.configure("Treeview", background="white", fieldbackground="white", foreground=c["text"], rowheight=36, font=("Arial", 10), borderwidth=0)
        style.configure("Treeview.Heading", background="#E2E8F0", foreground=c["navy"], font=("Arial", 10, "bold"), padding=10)
        style.map("Treeview", background=[("selected", "#BFDBFE")], foreground=[("selected", c["navy"])])
        style.configure("TCombobox", padding=6, fieldbackground="white", background="white")

    def create_widgets(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        self.create_header()

        main = ttk.Frame(self.root, padding=18)
        main.grid(row=1, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        self.create_task_form(main)
        self.create_task_table(main)
        self.create_statistics(main)

    def create_header(self):
        header = ttk.Frame(self.root, padding=(22, 17), style="Header.TFrame")
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)

        left = ttk.Frame(header, style="Header.TFrame")
        left.grid(row=0, column=0, sticky="w")

        ttk.Label(left, text="TickTime", style="HeaderTitle.TLabel").pack(anchor="w")

        ttk.Label(left, text="Organize your tasks. Manage your time.", style="HeaderSubtitle.TLabel").pack(anchor="w", pady=(3, 0))

        self.clock_label = ttk.Label(header, style="HeaderClock.TLabel")
        self.clock_label.grid(row=0, column=1, sticky="e")

    def create_task_form(self, parent):
        form = ttk.LabelFrame(parent, text="Task Information", padding=12)
        form.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        ttk.Label(form, text="Task Title").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.title_entry = ttk.Entry(form)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew", ipady=4)

        ttk.Label(form, text="Due Date").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.due_entry = ttk.Entry(form)
        self.due_entry.grid(row=0, column=3, padx=5, pady=5, sticky="ew", ipady=4)

        ttk.Label(form, text="Format: YYYY-MM-DD HH:MM", foreground=self.colors["muted"]).grid(row=1, column=3, padx=5, sticky="w")

        ttk.Label(form, text="Description").grid(row=2, column=0, padx=5, pady=5, sticky="nw")

        self.description_text = tk.Text(form, height=3, font=("Arial", 10),
            wrap="word", relief="solid", borderwidth=1,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["blue"],
            bg="white", fg=self.colors["text"],
            padx=8, pady=6)
        self.description_text.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky="ew")

        buttons = ttk.Frame(form)
        buttons.grid(row=3, column=0, columnspan=4, sticky="w", pady=(8, 0))

        self.make_button(buttons, "+ Add Task", self.add_task, "Add.TButton")
        self.make_button(buttons, "Update Task", self.update_task, "Update.TButton")
        self.make_button(buttons, "Clear All", self.clear_all_tasks, "Delete.TButton")

    def create_task_table(self, parent):
        frame = ttk.LabelFrame(parent, text="Task Management", padding=12)
        frame.grid(row=1, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        filter_frame = ttk.Frame(frame)
        filter_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(filter_frame, text="Filter:",font=("Arial", 10, "bold")).pack(side="left", padx=(0, 8))

        self.filter_var = tk.StringVar(value="All Tasks")
        filter_box = ttk.Combobox(filter_frame, textvariable=self.filter_var, values=["All Tasks", "Pending", "Completed", "Overdue"], state="readonly", width=18)
        filter_box.pack(side="left")
        filter_box.bind("<<ComboboxSelected>>", lambda event: self.refresh_tasks())

        ttk.Button(filter_frame, text="Refresh", command=self.refresh_tasks).pack(side="right")

        columns = ("id", "title", "description", "due_at", "created_at", "completed_at", "status")

        self.task_table = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")

        headings = {"id": "ID", "title": "Title", "description": "Description","due_at": "Due Date", "created_at": "Created At","completed_at": "Completed At", "status": "Status"}

        widths = {"id": 50, "title": 170, "description": 220, "due_at": 145, "created_at": 145, "completed_at": 145, "status": 105}

        for column in columns:
            self.task_table.heading(column, text=headings[column])
            self.task_table.column(column, width=widths[column],
                minwidth=45 if column == "id" else 100,
                anchor="center" if column in ("id", "due_at", "created_at", "completed_at", "status") else "w")

        vertical = ttk.Scrollbar(frame, orient="vertical", command=self.task_table.yview)
        horizontal = ttk.Scrollbar(frame, orient="horizontal", command=self.task_table.xview)

        self.task_table.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)

        self.task_table.grid(row=1, column=0, sticky="nsew")
        vertical.grid(row=1, column=1, sticky="ns")
        horizontal.grid(row=2, column=0, sticky="ew")

        self.task_table.tag_configure("completed", foreground="#15803D", background="#F0FDF4")
        self.task_table.tag_configure("overdue", foreground="#DC2626", background="#FEF2F2")
        self.task_table.tag_configure("pending", foreground="#1E293B", background="white")

        self.task_table.bind("<<TreeviewSelect>>", self.on_select)

        actions = ttk.Frame(frame)
        actions.grid(row=3, column=0, sticky="w", pady=(10, 0))

        self.make_button(actions, "Complete / Undo", self.toggle_complete, "Complete.TButton")
        self.make_button(actions, "Delete Task", self.delete_task, "Delete.TButton")

    def make_button(self, parent, text, command, style=None):
        button = ttk.Button(parent, text=text, command=command, style=style)
        button.pack(side="left", padx=5)
        return button

    def create_statistics(self, parent):
        frame = ttk.Frame(parent)
        frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))

        for col in range(4):
            frame.columnconfigure(col, weight=1)

        self.stat_labels = {}
        stats = [
            ("total", "TOTAL TASKS", "#2563EB", "#EFF6FF"),
            ("pending", "PENDING", "#D97706", "#FFFBEB"),
            ("completed", "COMPLETED", "#16A34A", "#F0FDF4"),
            ("overdue", "OVERDUE", "#DC2626", "#FEF2F2")]

        for col, (key, title, fg, bg) in enumerate(stats):
            card = tk.Frame(frame, bg=bg, highlightbackground=self.colors["border"], highlightthickness=1)
            card.grid(row=0, column=col, sticky="ew", padx=4)

            tk.Label(card, text=title, bg=bg, fg=self.colors["muted"], font=("Arial", 8, "bold")).pack(pady=(4, 0))

            label = tk.Label(card, text="0", bg=bg, fg=fg, font=("Arial", 14, "bold"))
            label.pack(pady=(0, 4))
            self.stat_labels[key] = label

    def validate_input(self):
        title = self.title_entry.get().strip()
        description = self.description_text.get("1.0", tk.END).strip()
        due_at = self.due_entry.get().strip()

        if not title:
            messagebox.showwarning("Warning", "Please enter a task title.")
            return None

        if due_at:
            try:
                datetime.strptime(due_at, "%Y-%m-%d %H:%M")
            except ValueError:
                messagebox.showwarning("Invalid Date", "Please use YYYY-MM-DD HH:MM format.")
                return None

        return title, description, due_at

    def add_task(self):
        data = self.validate_input()
        if data is None:
            return

        try:
            self.db.add_task(*data)
            self.clear_form()
            self.refresh_tasks()
            messagebox.showinfo("Success", "Task added successfully.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def update_task(self):
        if self.selected_id is None:
            messagebox.showwarning("Warning", "Please select a task to update.")
            return

        data = self.validate_input()
        if data is None:
            return

        try:
            self.db.update_task(self.selected_id, *data)
            self.clear_form()
            self.refresh_tasks()
            messagebox.showinfo("Success", "Task updated successfully.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def delete_task(self):
        if self.selected_id is None:
            messagebox.showwarning("Warning", "Please select a task to delete.")
            return

        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this task?"):
            return

        try:
            self.db.delete_task(self.selected_id)
            self.clear_form()
            self.refresh_tasks()
            messagebox.showinfo("Success", "Task deleted successfully.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def clear_all_tasks(self):
        if not self.db.get_tasks():
            messagebox.showinfo("Information", "There are no tasks to clear.")
            return

        if not messagebox.askyesno(
            "Confirm Clear All",
            "Are you sure you want to delete ALL tasks?\n"
            "This action cannot be undone."
        ):
            return

        try:
            self.db.delete_all_tasks()
            self.clear_form()
            self.refresh_tasks()
            messagebox.showinfo("Success", "All tasks have been deleted.")
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def toggle_complete(self):
        if self.selected_id is None:
            messagebox.showwarning("Warning", "Please select a task first.")
            return

        try:
            self.db.toggle_complete(self.selected_id)
            self.clear_form()
            self.refresh_tasks()
        except sqlite3.Error as error:
            messagebox.showerror("Database Error", str(error))

    def refresh_tasks(self):
        self.task_table.delete(*self.task_table.get_children())

        tasks = self.db.get_tasks()
        now = datetime.now()
        counts = {
            "total": len(tasks),
            "pending": 0,
            "completed": 0,
            "overdue": 0
        }

        filter_value = self.filter_var.get()

        for task in tasks:
            task_id, title, description, due_at, created, done_at, completed = task
            description = description or ""
            due_at = due_at or ""
            created = created or ""
            done_at = done_at or ""

            if completed:
                status, tag = "Completed", "completed"
                counts["completed"] += 1
            else:
                status, tag = "Pending", "pending"
                counts["pending"] += 1

                if due_at:
                    try:
                        due_date = datetime.strptime(
                            due_at, "%Y-%m-%d %H:%M"
                        )
                        if due_date < now:
                            status, tag = "Overdue", "overdue"
                            counts["overdue"] += 1
                    except ValueError:
                        pass

            if filter_value != "All Tasks" and status != filter_value:
                continue

            self.task_table.insert(
                "", "end",
                values=(
                    task_id, title, description,
                    due_at or "No deadline", created,
                    done_at or "-", status
                ),
                tags=(tag,)
            )

        for key, value in counts.items():
            self.stat_labels[key].config(text=str(value))

    def on_select(self, event):
        selection = self.task_table.selection()
        if not selection:
            return

        values = self.task_table.item(selection[0], "values")
        self.selected_id = int(values[0])
        task = self.db.get_task(self.selected_id)

        if task is None:
            return

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, task[1])

        self.description_text.delete("1.0", tk.END)
        self.description_text.insert("1.0", task[2] or "")
        
        self.due_entry.delete(0, tk.END)
        self.due_entry.insert(0, task[3] or "")

    def clear_form(self):
        self.selected_id = None
        self.title_entry.delete(0, tk.END)
        self.description_text.delete("1.0", tk.END)
        self.due_entry.delete(0, tk.END)

        for item in self.task_table.selection():
            self.task_table.selection_remove(item)

    def update_clock(self):
        self.clock_label.config(text=datetime.now().strftime("%d-%m-%Y | %H:%M:%S"))
        self.root.after(1000, self.update_clock)

    def on_close(self):
        self.db.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TickTimeApp(root)
    root.mainloop()
