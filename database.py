
import sqlite3
from datetime import datetime
from pathlib import Path


class Database:
    def __init__(self):
        self.conn = sqlite3.connect(
            Path(__file__).with_name("database.db")
        )
        self.create_table()

    def create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_at TEXT,
                created_at TEXT DEFAULT '',
                completed_at TEXT,
                completed INTEGER DEFAULT 0
            )
        """)

        columns = {
            row[1] for row in
            self.conn.execute("PRAGMA table_info(tasks)")
        }

        definitions = {
            "description": "TEXT",
            "due_at": "TEXT",
            "created_at": "TEXT DEFAULT ''",
            "completed_at": "TEXT",
            "completed": "INTEGER DEFAULT 0"
        }

        for name, definition in definitions.items():
            if name not in columns:
                self.conn.execute(
                    f"ALTER TABLE tasks ADD COLUMN {name} {definition}"
                )

        self.conn.commit()

    def add_task(self, title, description, due_at):
        created = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if not self.get_tasks():
            self.conn.execute(
                "DELETE FROM sqlite_sequence WHERE name = 'tasks'"
            )

        self.conn.execute("""
            INSERT INTO tasks (title, description, due_at, created_at)
            VALUES (?, ?, ?, ?)
        """, (title, description, due_at, created))

        self.conn.commit()

    def get_tasks(self):
        return self.conn.execute("""
            SELECT id, title, description, due_at,
                   created_at, completed_at, completed
            FROM tasks ORDER BY id ASC
        """).fetchall()

    def get_task(self, task_id):
        return self.conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()

    def update_task(self, task_id, title, description, due_at):
        self.conn.execute("""
            UPDATE tasks SET title=?, description=?, due_at=?
            WHERE id=?
        """, (title, description, due_at, task_id))
        self.conn.commit()

    def renumber_tasks(self):
        tasks = self.get_tasks()
        self.conn.execute("UPDATE tasks SET id = -id")

        for new_id, task in enumerate(tasks, 1):
            self.conn.execute(
                "UPDATE tasks SET id=? WHERE id=?",
                (new_id, -task[0])
            )

        self.conn.execute(
            "DELETE FROM sqlite_sequence WHERE name='tasks'"
        )

        if tasks:
            self.conn.execute(
                "INSERT INTO sqlite_sequence VALUES ('tasks', ?)",
                (len(tasks),)
            )

    def delete_task(self, task_id):
        self.conn.execute(
            "DELETE FROM tasks WHERE id=?", (task_id,)
        )
        self.renumber_tasks()
        self.conn.commit()

    def delete_all_tasks(self):
        self.conn.execute("DELETE FROM tasks")
        self.conn.execute(
            "DELETE FROM sqlite_sequence WHERE name='tasks'"
        )
        self.conn.commit()

    def toggle_complete(self, task_id):
        task = self.get_task(task_id)
        if task is None:
            return

        completed = 1 - task[6]
        completed_at = (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if completed else None
        )

        self.conn.execute("""
            UPDATE tasks SET completed=?, completed_at=?
            WHERE id=?
        """, (completed, completed_at, task_id))
        self.conn.commit()

    def close(self):
        self.conn.close()
