import sqlite3
from models.user import User
from models.goal import Goal
from models.event import Event
from models.reminder import Reminder
from models.appointment import Appointment
from models.task import Task
from models.budget import Budget
from models.expense import Expense

class LocalRepository:
    def __init__(self, path="personal_assistant.db"):
        self.path = path
        self._init_tables()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _init_tables(self):
        conn = self._connect()
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                ID TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                passwordHash TEXT NOT NULL,
                phone TEXT,
                birthDate TEXT
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                ID TEXT PRIMARY KEY,
                ownerID TEXT NOT NULL,
                title TEXT NOT NULL,
                targetDate TEXT,
                progress INTEGER DEFAULT 0,
                status TEXT DEFAULT 'In Progress'
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS events (
                ID TEXT PRIMARY KEY,
                ownerID TEXT NOT NULL,
                title TEXT NOT NULL,
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                location TEXT,
                notes TEXT,
                reminder_trigger TEXT,
                reminder_delivered INTEGER DEFAULT 0
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                ID TEXT PRIMARY KEY,
                ownerID TEXT NOT NULL,
                title TEXT NOT NULL,
                start TEXT NOT NULL,
                end TEXT NOT NULL,
                location TEXT,
                notes TEXT
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                ID TEXT PRIMARY KEY,
                ownerID TEXT NOT NULL,
                title TEXT NOT NULL,
                dueDate TEXT,
                dueTime TEXT,
                priority TEXT,
                status TEXT,
                description TEXT
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS budgets (
                ID TEXT PRIMARY KEY,
                ownerID TEXT NOT NULL,
                amount REAL,
                startDate TEXT,
                endDate TEXT,
                category TEXT,
                threshold INTEGER
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                ID TEXT PRIMARY KEY,
                ownerID TEXT NOT NULL,
                amount REAL,
                date TEXT,
                category TEXT,
                description TEXT
            )
        """)

        conn.commit()
        conn.close()

    def save(self, record):
        conn = self._connect()
        cur = conn.cursor()
        try:
            if isinstance(record, User):
                cur.execute("""
                    INSERT OR REPLACE INTO users (ID, name, email, passwordHash, phone, birthDate)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (record.ID, record.name, record.email, record.passwordHash, record.phone, record.birthDate))

            elif isinstance(record, Goal):
                cur.execute("""
                    INSERT OR REPLACE INTO goals (ID, ownerID, title, targetDate, progress, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (record.ID, record.ownerID, record.title, record.targetDate, record.progress, record.status))

            elif isinstance(record, Event):
                trig = record.reminder.trigger if record.reminder else None
                deliv = int(record.reminder.delivered) if record.reminder else 0
                cur.execute("""
                        INSERT OR REPLACE INTO events (ID, ownerID, title, start, end, location, notes, reminder_trigger, reminder_delivered)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (record.ID, record.ownerID, record.title, record.start, record.end, record.location, record.notes, trig, deliv))
            elif isinstance(record, Appointment):
                cur.execute("""
                    INSERT OR REPLACE INTO appointments (ID, ownerID, title, start, end, location, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (record.ID, record.ownerID, record.title, record.start, record.end, record.location, record.notes))
            elif isinstance(record, Task):
                cur.execute("""
                    INSERT OR REPLACE INTO tasks (ID, ownerID, title, dueDate, dueTime, priority, description, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (record.ID, record.ownerID, record.title, record.dueDate, record.dueTime, record.priority, record.description, record.status))
            elif isinstance(record, Budget):
                cur.execute("""
                    INSERT OR REPLACE INTO budgets (ID, ownerID, amount, startDate, endDate, category, threshold)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (record.ID, record.ownerID, str(record.amount), record.startDate, record.endDate, record.category, record.threshold))
            elif isinstance(record, Expense):
                cur.execute("""
                    INSERT OR REPLACE INTO expenses (ID, ownerID, amount, date, category, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (record.ID, record.ownerID, str(record.amount), record.date, record.category, record.description))
            else:
                raise ValueError("Unsupported record type")    
            conn.commit()
        except sqlite3.IntegrityError:
            raise ValueError("Record already exists (duplicate email or ID)")
        finally:
            conn.close()


    def delete(self, table_name, record_id, owner_id):
        allowed_tables = (
            "goals",
            "events",
            "appointments",
            "tasks",
            "budgets",
            "expenses"
        )

        if table_name not in allowed_tables:
            raise ValueError("Invalid table name")

        conn = self._connect()

        try:
            cur = conn.cursor()

            cur.execute(
                f"DELETE FROM {table_name} "
                "WHERE ID = ? AND ownerID = ?",
                (record_id, owner_id)
            )

            conn.commit()

            return cur.rowcount > 0

        finally:
            conn.close()


    def list(self, record_type, owner_id):
        conn = self._connect()
        cur = conn.cursor()
        results = []

        if record_type == "goal":
            cur.execute("SELECT * FROM goals WHERE ownerID = ?", (owner_id,))
            for r in cur.fetchall():
                results.append(Goal(r[1], r[2], r[3], r[4], r[5], ID=r[0]))

        elif record_type == "event":
            cur.execute("SELECT * FROM events WHERE ownerID = ? ORDER BY start", (owner_id,))
            for r in cur.fetchall():
                rem = Reminder(r[7], bool(r[8])) if r[7] else None
                results.append(Event(r[1], r[2], r[3], r[4], r[5], r[6], reminder=rem, ID=r[0]))
        elif record_type == "appointment":
            cur.execute("SELECT * FROM appointments WHERE ownerID = ? ORDER BY start", (owner_id,))
            for r in cur.fetchall():
                results.append(Appointment(r[1], r[2], r[3], r[4], r[5], r[6], ID=r[0]))
        elif record_type == "task":
            cur.execute("SELECT * FROM tasks WHERE ownerID = ?", (owner_id,))
            for r in cur.fetchall():
                results.append(Task(r[1], r[2], r[3], r[4], r[5], r[6], r[7], ID=r[0]))
        elif record_type == "budget":
            cur.execute("SELECT * FROM budgets WHERE ownerID = ?", (owner_id,))
            for r in cur.fetchall():
                results.append(Budget(r[1], r[2], r[3], r[4], r[5], r[6], ID=r[0]))
        elif record_type == "expense":
            cur.execute("SELECT * FROM expenses WHERE ownerID = ?", (owner_id,))
            for r in cur.fetchall():
                results.append(Expense(r[1], r[2], r[3], r[4], r[5], ID=r[0]))
        else:
            raise ValueError("Unsupported record type")        
        conn.close()
        return results

    def findUser(self, email):
        conn = self._connect()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
        r = cur.fetchone()
        conn.close()
        if r:
            return User(r[1], r[2], r[3], r[4], r[5], ID=r[0])
        return None