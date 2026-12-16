from datetime import date, datetime, timedelta

from models.user import User
from models.goal import Goal
from models.event import Event
from models.appointment import Appointment
from models.task import Task
from models.budget import Budget
from models.expense import Expense
from models.timed_item import TimedItem
from models.owned_record import OwnedRecord

class AssistantController:
    def __init__(self, session, repository):
        self.session = session
        self.repository = repository
        self.current_user = None

    def register_user(self, name, email, password, phone="", birth_date=""):
        user = User(name, email, phone=phone, birthDate=birth_date)
        user.register(password)
        self.repository.save(user)
        self.session.login(user, password)
        self.current_user = user
        return user

    def login_user(self, email, password):
        user = self.repository.findUser(email)
        if user and self.session.login(user, password):
            self.current_user = user
            return True
        return False

    def logout_user(self):
        self.session.logout()
        self.current_user = None

    
    def _require_login(self):
        if not self.session.authorize():
            raise PermissionError("User not logged in")

    def _require_owner(self, record):
        self._require_login()

        if not isinstance(record, OwnedRecord):
            raise TypeError("Invalid owned record")

        if not record.belongsTo(self.session.ownerID):
            raise PermissionError(
                "You cannot access another user's records"
            )
    
    def save(self, record, allow_conflict=False):
        self._require_owner(record)

        if isinstance(record, TimedItem):
            if not record.validInterval():
                raise ValueError(
                    "Invalid title or time interval"
                )

        elif isinstance(record, Task):
            record.validate()

        elif isinstance(record, Budget):
            record.validate()

            budgets = self.repository.list(
                "budget", self.session.ownerID
            )

            for existing in budgets:
                if existing.ID == record.ID:
                    continue

                if record.overlaps(existing):
                    raise ValueError(
                        "An overlapping budget already exists "
                        "for this scope"
                    )

        elif isinstance(record, Expense):
            record.validate()

        if isinstance(record, (Appointment, Task)):
            conflicts = self.checkConflicts(record)

            if conflicts and not allow_conflict:
                titles = ", ".join(
                    item.title for item in conflicts
                )

                raise ValueError(
                    f"Scheduling conflict with: {titles}"
                )

        self.repository.save(record)

        if isinstance(record, (Budget, Expense)):
            self.refreshBudgets()

        return True


    def delete(self, table_name, record_id):
        self._require_login()

        deleted = self.repository.delete(
            table_name,
            record_id,
            self.session.ownerID
        )

        if deleted and table_name in (
            "budgets", "expenses"
        ):
            self.refreshBudgets()

        return deleted



    def get_records(self, record_type):
        if not self.session.authorize():
            return []

        if record_type == "budget":
            return self.refreshBudgets()

        return self.repository.list(
            record_type,
            self.session.ownerID
        )


    def deliverReminders(self):
        if not self.session.authorize():
            return []
        events = self.repository.list("event", self.session.ownerID)
        due_events = []
        for ev in events:
            if ev.reminder and ev.reminder.isDue():
                ev.reminder.markDelivered()
                self.repository.save(ev)
                due_events.append(ev)
        return due_events


    def checkConflicts(self, item):
        self._require_owner(item)

        uid = self.session.ownerID
        conflicts = []

        appointments = self.repository.list(
            "appointment", uid
        )

        tasks = self.repository.list(
            "task", uid
        )

        if isinstance(item, Appointment):

            for existing in appointments:

                if existing.ID == item.ID:
                    continue

                if item.overlaps(existing):
                    conflicts.append(existing)

            start = datetime.strptime(
                item.start, "%Y-%m-%d %H:%M"
            )

            end = datetime.strptime(
                item.end, "%Y-%m-%d %H:%M"
            )

            for task in tasks:

                if task.status == "Done":
                    continue

                if not task.dueTime:
                    continue

                due = task.dueDateTime()

                if start <= due < end:
                    conflicts.append(task)

        elif isinstance(item, Task):

            if item.status == "Done":
                return []

            if not item.dueTime:
                return []

            due = item.dueDateTime()

            for appointment in appointments:

                start = datetime.strptime(
                    appointment.start,
                    "%Y-%m-%d %H:%M"
                )

                end = datetime.strptime(
                    appointment.end,
                    "%Y-%m-%d %H:%M"
                )

                if start <= due < end:
                    conflicts.append(appointment)

        return conflicts



    def refreshBudgets(self):
        self._require_login()

        uid = self.session.ownerID

        budgets = self.repository.list(
            "budget", uid
        )

        expenses = self.repository.list(
            "expense", uid
        )

        for budget in budgets:
            budget.recalculate(expenses)

        return budgets



    def dashboard(
        self,
        goal_status=None,
        goal_start=None,
        goal_end=None,
        finance_category=None,
        finance_start=None,
        finance_end=None
    ):
        self._require_login()

        valid_goal_statuses = (
            None,
            "All",
            "In Progress",
            "Completed",
            "Abandoned"
        )

        if goal_status not in valid_goal_statuses:
            raise ValueError("Invalid goal status filter")

        valid_categories = (
            None,
            "All",
            "Overall"
        ) + Budget.CATEGORIES

        if finance_category not in valid_categories:
            raise ValueError("Invalid finance category")

        for value in (
            goal_start,
            goal_end,
            finance_start,
            finance_end
        ):
            if value:
                date.fromisoformat(value)

        if goal_start and goal_end:
            if date.fromisoformat(goal_start) > \
                    date.fromisoformat(goal_end):

                raise ValueError(
                    "Invalid goal date range"
                )

        if finance_start and finance_end:
            if date.fromisoformat(finance_start) > \
                    date.fromisoformat(finance_end):

                raise ValueError(
                    "Invalid finance date range"
                )

        today = date.today()
        next_week = today + timedelta(days=6)

        # 1. Upcoming appointments and events

        appointments = self.get_records("appointment")
        events = self.get_records("event")

        upcoming = []

        for item in appointments + events:

            start_date = datetime.strptime(
                item.start, "%Y-%m-%d %H:%M"
            ).date()

            if today <= start_date <= next_week:
                upcoming.append(item)

        upcoming.sort(
            key=lambda item: item.start
        )

        # 2. Pending and overdue tasks

        tasks = self.get_records("task")

        pending_tasks = [
            task for task in tasks
            if task.status != "Done"
        ]

        priority_order = {
            "High": 0,
            "Medium": 1,
            "Low": 2
        }

        now = datetime.now()

        pending_tasks.sort(
            key=lambda task: (
                not task.isOverdue(now),
                task.dueDateTime(),
                priority_order.get(task.priority, 3)
            )
        )

        # 3. Goals and goal filters

        goals = self.get_records("goal")

        selected_status = goal_status or "In Progress"

        if selected_status != "All":
            goals = [
                goal for goal in goals
                if goal.status == selected_status
            ]

        if goal_start:
            start = date.fromisoformat(goal_start)

            goals = [
                goal for goal in goals
                if goal.targetDate
                and date.fromisoformat(
                    goal.targetDate
                ) >= start
            ]

        if goal_end:
            end = date.fromisoformat(goal_end)

            goals = [
                goal for goal in goals
                if goal.targetDate
                and date.fromisoformat(
                    goal.targetDate
                ) <= end
            ]

        goals.sort(
            key=lambda goal: goal.targetDate or ""
        )

        # 4. Current budgets and finance filters

        budgets = self.refreshBudgets()

        current_budgets = []

        for budget in budgets:

            if budget.startDate:
                start = date.fromisoformat(
                    budget.startDate
                )

                if today < start:
                    continue

            if budget.endDate:
                end = date.fromisoformat(
                    budget.endDate
                )

                if today > end:
                    continue

            current_budgets.append(budget)

        if finance_category:
            if finance_category != "All":
                current_budgets = [
                    budget for budget in current_budgets
                    if budget.category == finance_category
                ]

        if finance_start:
            start = date.fromisoformat(finance_start)

            current_budgets = [
                budget for budget in current_budgets
                if not budget.endDate
                or date.fromisoformat(
                    budget.endDate
                ) >= start
            ]

        if finance_end:
            end = date.fromisoformat(finance_end)

            current_budgets = [
                budget for budget in current_budgets
                if not budget.startDate
                or date.fromisoformat(
                    budget.startDate
                ) <= end
            ]

        # 5. Return dashboard data

        return {
            "upcoming": upcoming,
            "tasks": pending_tasks,
            "goals": goals,
            "budgets": current_budgets
        }
