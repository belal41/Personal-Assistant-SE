from models.goal import Goal
from models.event import Event
from models.appointment import Appointment
from models.task import Task
from models.budget import Budget
from models.expense import Expense
from datetime import date
from decimal import InvalidOperation
class AssistantView:
    def __init__(self, controller):
        self.controller = controller

    def showWarning(self, message):
        print(f"\n[Warning] {message}")


    def showDashboard(self):
        filters = {}
        while True:
            try:
                data = self.controller.dashboard(
                    **filters
                )
                print("\n" + "=" * 55)
                print("PERSONAL ASSISTANT DASHBOARD")
                print("=" * 55)
                # Upcoming appointments and events
                print("\n--- Upcoming Schedule ---")
                if not data["upcoming"]:
                    print("No upcoming appointments or events.")
                for item in data["upcoming"]:
                    item_type = type(item).__name__
                    print(
                        f"[{item_type}] {item.title}"
                        f" | {item.start} -> {item.end}"
                        f" | Location: {item.location}"
                    )
                # Pending tasks
                print("\n--- Pending Tasks ---")
                if not data["tasks"]:
                    print("No pending tasks.")
                for task in data["tasks"]:
                    print(
                        f"{task.title}"
                        f" | Due: {task.dueDate}"
                        f" {task.dueTime or ''}"
                        f" | Priority: {task.priority}"
                        f" | Status: {task.displayStatus()}"
                    )
                # Goals
                print("\n--- Goals ---")
                if not data["goals"]:
                    print("No matching goals.")
                for goal in data["goals"]:
                    print(
                        f"{goal.title}"
                        f" | Progress: {goal.progress}%"
                        f" | Status: {goal.status}"
                        f" | Target: {goal.targetDate}"
                    )
                # Budgets
                print("\n--- Current Budgets ---")
                if not data["budgets"]:
                    print("No matching budgets.")
                for budget in data["budgets"]:
                    print(
                        f"{budget.category}"
                        f" | Budget: {budget.amount:.2f} EGP"
                        f" | Spent: {budget.spent:.2f} EGP"
                        f" | Remaining: {budget.remaining:.2f} EGP"
                        f" | Usage: {budget.usagePercentage():.1f}%"
                        f" | Status: {budget.warning}"
                    )
                # Dashboard menu
                print("\n--- Dashboard Options ---")
                print("1. Filter Goals")
                print("2. Filter Budgets")
                print("3. Reset Filters")
                print("4. Refresh Dashboard")
                print("0. Back")
                choice = self.submit("Choice")
                if choice == "1":
                    print(
                        "Statuses: All, In Progress, "
                        "Completed, Abandoned"
                    )
                    status = self.submit(
                        "Goal Status (optional)"
                    )
                    start = self.submit(
                        "Target Date From "
                        "(YYYY-MM-DD or empty)"
                    )
                    end = self.submit(
                        "Target Date To "
                        "(YYYY-MM-DD or empty)"
                    )
                    new_filters = {
                        **filters,
                        "goal_status": status or None,
                        "goal_start": start or None,
                        "goal_end": end or None
                    }
                    self.controller.dashboard(
                        **new_filters
                    )
                    filters = new_filters
                elif choice == "2":
                    print(
                        "Categories: All, Overall, Food, "
                        "Transport, Education, Health, "
                        "Entertainment, Bills, Other"
                    )
                    category = self.submit(
                        "Category (optional)"
                    )
                    start = self.submit(
                        "Period From "
                        "(YYYY-MM-DD or empty)"
                    )
                    end = self.submit(
                        "Period To "
                        "(YYYY-MM-DD or empty)"
                    )
                    new_filters = {
                        **filters,
                        "finance_category": category or None,
                        "finance_start": start or None,
                        "finance_end": end or None
                    }
                    self.controller.dashboard(
                        **new_filters
                    )
                    filters = new_filters
                elif choice == "3":
                    filters = {}
                    print("Filters reset successfully.")
                elif choice == "4":
                    print("Dashboard refreshed.")
                elif choice == "0":
                    break
                else:
                    self.showWarning("Invalid choice.")
            except ValueError as e:
                self.showWarning(str(e))


    def submit(self, prompt):
        return input(f"{prompt}: ").strip()

    def run(self):
        while True:
            if not self.controller.session.authorize():
                print("\n=== Personal Assistant ===")
                print("1. Register")
                print("2. Login")
                print("0. Exit")
                choice = self.submit("Choice")

                try:
                    if choice == "1":
                        name = self.submit("Name")
                        email = self.submit("Email")
                        pw = self.submit("Password")
                        phone = self.submit("Phone (optional)")
                        bdate = self.submit("Birth Date YYYY-MM-DD (optional)")
                        self.controller.register_user(name, email, pw, phone, bdate)
                        print(f"Welcome, {self.controller.current_user.name}!")
                    elif choice == "2":
                        email = self.submit("Email")
                        pw = self.submit("Password")
                        if self.controller.login_user(email, pw):
                            print("Login successful.")
                            reminders = self.controller.deliverReminders()
                            for r in reminders:
                                self.showWarning(f"Event Reminder: {r.title} at {r.start}")
                        else:
                            self.showWarning("Invalid email or password.")
                    elif choice == "0":
                        break
                    else:
                        self.showWarning("Invalid choice.")
                except ValueError as e:
                    self.showWarning(str(e))
            else:
                print(f"\n=== Main Menu ({self.controller.current_user.name}) ===")
                print("1. Dashboard")
                print("2. Profile & Password")
                print("3. Goals")
                print("4. Events")
                print("5. Appointments")
                print("6. Tasks")
                print("7. Budgets & Expenses")
                print("0. Logout")
                choice = self.submit("Choice")

                if choice == "1":
                    self.showDashboard()
                elif choice == "2":
                    self._profile_menu()
                elif choice == "3":
                    self._goals_menu()
                elif choice == "4":
                    self._events_menu()
                elif choice == "5":
                    self._appointments_menu()
                elif choice == "6":
                    self._tasks_menu()
                elif choice == "7":
                    self._finance_menu()
                elif choice == "0":
                    self.controller.logout_user()
                    print("Logged out.")
                else:
                    self.showWarning("Module not implemented yet or invalid choice.")

    def _profile_menu(self):
        user = self.controller.current_user
        while True:
            print("\n--- Profile ---")
            print("1. View Profile")
            print("2. Update Profile")
            print("3. Change Password")
            print("0. Back")
            c = self.submit("Choice")
            try:
                if c == "1":
                    print(f"ID: {user.ID} | Name: {user.name} | Email: {user.email} | Phone: {user.phone} | BirthDate: {user.birthDate}")
                elif c == "2":
                    name = self.submit("New Name")
                    email = self.submit("New Email")
                    phone = self.submit("New Phone")
                    bdate = self.submit("New Birth Date")
                    user.updateProfile(name, email, phone, bdate)
                    self.controller.repository.save(user)
                    print("Profile updated.")
                elif c == "3":
                    old_pw = self.submit("Current Password")
                    new_pw = self.submit("New Password")
                    if user.changePassword(old_pw, new_pw):
                        self.controller.repository.save(user)
                        print("Password changed.")
                    else:
                        self.showWarning("Current password is wrong.")
                elif c == "0":
                    break
            except ValueError as e:
                self.showWarning(str(e))

    def _goals_menu(self):
        uid = self.controller.session.ownerID
        while True:
            print("\n--- Goals ---")
            print("1. Add Goal")
            print("2. List Goals")
            print("3. Update Progress")
            print("4. Complete Goal")
            print("5. Abandon Goal")
            print("6. Delete Goal")
            print("0. Back")
            c = self.submit("Choice")
            try:
                if c == "1":
                    title = self.submit("Title")
                    tdate = self.submit("Target Date (YYYY-MM-DD)")
                    g = Goal(uid, title, tdate)
                    self.controller.save(g)
                    print(f"Goal added with ID: {g.ID}")
                elif c == "2":
                    goals = self.controller.get_records("goal")
                    for g in goals:
                        print(f"[{g.ID[:8]}] {g.title} | {g.progress}% | {g.status} | Target: {g.targetDate}")
                elif c in ["3", "4", "5"]:
                    short_id = self.submit("Enter Goal ID (first 8 chars)")
                    goals = self.controller.get_records("goal")
                    target = next((g for g in goals if g.ID.startswith(short_id)), None)
                    if not target:
                        self.showWarning("Goal not found.")
                        continue
                    if c == "3":
                        prog = int(self.submit("New Progress (0-100)"))
                        target.updateProgress(prog)
                    elif c == "4":
                        target.complete()
                    elif c == "5":
                        target.abandon()
                    self.controller.save(target)
                    print("Goal updated.")
                elif c == "6":
                    short_id = self.submit("Enter Goal ID (first 8 chars)")
                    goals = self.controller.get_records("goal")
                    target = next((g for g in goals if g.ID.startswith(short_id)), None)
                    if target and self.controller.delete("goals", target.ID):
                        print("Goal deleted.")
                    else:
                        self.showWarning("Goal not found.")
                elif c == "0":
                    break
            except ValueError as e:
                self.showWarning(str(e))

    def _events_menu(self):
        uid = self.controller.session.ownerID
        while True:
            print("\n--- Events ---")
            print("1. Add Event")
            print("2. List Events")
            print("3. Delete Event")
            print("0. Back")
            c = self.submit("Choice")
            try:
                if c == "1":
                    title = self.submit("Title")
                    start = self.submit("Start (YYYY-MM-DD HH:MM)")
                    end = self.submit("End (YYYY-MM-DD HH:MM)")
                    loc = self.submit("Location")
                    notes = self.submit("Notes")
                    trig = self.submit("Reminder Trigger (YYYY-MM-DD HH:MM or leave empty)")
                    ev = Event(uid, title, start, end, loc, notes)
                    if trig:
                        ev.configureReminder(trig)
                    self.controller.save(ev)
                    print(f"Event added with ID: {ev.ID}")
                elif c == "2":
                    events = self.controller.get_records("event")
                    for e in events:
                        rem_info = e.reminder.trigger if e.reminder else "None"
                        print(f"[{e.ID[:8]}] {e.title} | {e.start} -> {e.end} | Loc: {e.location} | Reminder: {rem_info}")
                elif c == "3":
                    short_id = self.submit("Enter Event ID (first 8 chars)")
                    events = self.controller.get_records("event")
                    target = next((e for e in events if e.ID.startswith(short_id)), None)
                    if target and self.controller.delete("events", target.ID):
                        print("Event deleted.")
                    else:
                        self.showWarning("Event not found.")
                elif c == "0":
                    break
            except ValueError as e:
                self.showWarning(str(e))
    
    def _select_record(self, records):
        if not records:
            print("No records available.")
            return None
        for index, record in enumerate(records, 1):

            name = getattr(record, "title", None)

            if name is None:
                name = getattr(record, "category", "Record")

            if hasattr(record, "amount"):
                name += f" | {record.amount:.2f} EGP"
            if isinstance(record, Expense):

                name += f" | {record.date}"

                if record.description:

                    name += f" | {record.description}"

            elif isinstance(record, Budget):

                if record.startDate and record.endDate:

                    name += (
                        f" | {record.startDate}"
                        f" to {record.endDate}"
                    )

            elif isinstance(record, Appointment):

                name += f" | {record.start}"

            elif isinstance(record, Task):

                name += f" | Due: {record.dueDate}"

            print(f"{index}. {name}")

        print("0. Cancel")

        choice = self.submit("Select record")

        try:
            index = int(choice)

            if index == 0:
                return None

            if 1 <= index <= len(records):
                return records[index - 1]

        except ValueError:
            pass

        self.showWarning("Invalid selection.")
        return None

    def _save_with_conflict_confirmation(self, record):

        conflicts = self.controller.checkConflicts(record)

        if conflicts:

            print("\nScheduling conflicts detected:")

            for item in conflicts:

                item_type = type(item).__name__

                print(f"- [{item_type}] {item.title}")

                if isinstance(item, Appointment):
                    print(f"  {item.start} -> {item.end}")

                elif isinstance(item, Task):
                    print(
                        f"  Due: {item.dueDate} "
                        f"{item.dueTime}"
                    )

            confirm = self.submit(
                "Save anyway? (y/n)"
            ).lower()

            if confirm != "y":
                print("Operation cancelled.")
                return False

            self.controller.save(
                record,
                allow_conflict=True
            )

        else:

            self.controller.save(record)

        return True

    def _appointments_menu(self):

        while True:

            print("\n=== Appointments ===")
            print("1. Add Appointment")
            print("2. View Appointments")
            print("3. Edit Appointment")
            print("4. Delete Appointment")
            print("0. Back")

            choice = self.submit("Choice")

            try:

                # Add appointment

                if choice == "1":

                    title = self.submit("Title")

                    start = self.submit(
                        "Start (YYYY-MM-DD HH:MM)"
                    )

                    end = self.submit(
                        "End (YYYY-MM-DD HH:MM)"
                    )

                    location = self.submit("Location")

                    notes = self.submit("Notes")

                    appointment = Appointment(
                        self.controller.session.ownerID,
                        title,
                        start,
                        end,
                        location,
                        notes
                    )

                    if not appointment.validInterval():
                        raise ValueError(
                            "Invalid title or time interval"
                        )

                    if self._save_with_conflict_confirmation(
                        appointment
                    ):
                        print("Appointment added successfully.")


                # View appointments

                elif choice == "2":

                    appointments = self.controller.get_records(
                        "appointment"
                    )

                    if not appointments:
                        print("No appointments found.")

                    for index, appointment in enumerate(
                        appointments, 1
                    ):

                        print(f"\nAppointment {index}")
                        print(f"Title: {appointment.title}")
                        print(f"Start: {appointment.start}")
                        print(f"End: {appointment.end}")
                        print(f"Location: {appointment.location}")
                        print(f"Notes: {appointment.notes}")


                # Edit appointment

                elif choice == "3":

                    appointments = self.controller.get_records(
                        "appointment"
                    )

                    appointment = self._select_record(
                        appointments
                    )

                    if appointment is None:
                        continue

                    print("Press Enter to keep existing values.")

                    title = self.submit(
                        f"Title [{appointment.title}]"
                    )

                    start = self.submit(
                        f"Start [{appointment.start}]"
                    )

                    end = self.submit(
                        f"End [{appointment.end}]"
                    )

                    location = self.submit(
                        f"Location [{appointment.location}]"
                    )

                    notes = self.submit(
                        f"Notes [{appointment.notes}]"
                    )

                    updated = Appointment(
                        appointment.ownerID,
                        title or appointment.title,
                        start or appointment.start,
                        end or appointment.end,
                        location or appointment.location,
                        notes or appointment.notes,
                        ID=appointment.ID
                    )

                    if not updated.validInterval():
                        raise ValueError(
                            "Invalid title or time interval"
                        )

                    if self._save_with_conflict_confirmation(
                        updated
                    ):
                        print("Appointment updated successfully.")


                # Delete appointment

                elif choice == "4":

                    appointments = self.controller.get_records(
                        "appointment"
                    )

                    appointment = self._select_record(
                        appointments
                    )

                    if appointment is None:
                        continue

                    confirm = self.submit(
                        f"Delete '{appointment.title}'? (y/n)"
                    ).lower()

                    if confirm == "y":

                        deleted = self.controller.delete(
                            "appointments",
                            appointment.ID
                        )

                        if deleted:
                            print(
                                "Appointment deleted successfully."
                            )
                        else:
                            self.showWarning(
                                "Appointment could not be deleted."
                            )

                    else:
                        print("Deletion cancelled.")


                # Return to main menu

                elif choice == "0":

                    break

                else:

                    self.showWarning("Invalid choice.")

            except (ValueError, PermissionError) as e:

                self.showWarning(str(e))

    def _tasks_menu(self):

        while True:

            print("\n=== Tasks ===")
            print("1. Add Task")
            print("2. View Tasks")
            print("3. Edit Task")
            print("4. Update Task Status")
            print("5. Delete Task")
            print("0. Back")

            choice = self.submit("Choice")

            try:

                # 1. Add task

                if choice == "1":

                    title = self.submit("Title")

                    due_date = self.submit(
                        "Due Date (YYYY-MM-DD)"
                    )

                    due_time = self.submit(
                        "Due Time (HH:MM or empty)"
                    )

                    print("Priorities: High, Medium, Low")

                    priority = self.submit(
                        "Priority [Medium]"
                    ) or "Medium"

                    description = self.submit(
                        "Description"
                    )

                    task = Task(
                        self.controller.session.ownerID,
                        title,
                        due_date,
                        due_time,
                        priority,
                        "To Do",
                        description
                    )

                    task.validate()

                    if self._save_with_conflict_confirmation(
                        task
                    ):
                        print("Task added successfully.")


                # 2. View tasks

                elif choice == "2":

                    tasks = self.controller.get_records(
                        "task"
                    )

                    if not tasks:
                        print("No tasks found.")

                    tasks.sort(
                        key=lambda task: (
                            task.status == "Done",
                            not task.isOverdue(),
                            task.dueDateTime()
                        )
                    )

                    for index, task in enumerate(tasks, 1):

                        print(f"\nTask {index}")
                        print(f"Title: {task.title}")
                        print(f"Due Date: {task.dueDate}")
                        print(
                            f"Due Time: "
                            f"{task.dueTime or 'Not specified'}"
                        )
                        print(f"Priority: {task.priority}")
                        print(f"Status: {task.displayStatus()}")
                        print(
                            f"Description: {task.description}"
                        )


                # 3. Edit task

                elif choice == "3":

                    tasks = self.controller.get_records(
                        "task"
                    )

                    task = self._select_record(tasks)

                    if task is None:
                        continue

                    print(
                        "Press Enter to keep existing values."
                    )

                    print(
                        "Enter '-' to clear due time "
                        "or description."
                    )

                    title = self.submit(
                        f"Title [{task.title}]"
                    )

                    due_date = self.submit(
                        f"Due Date [{task.dueDate}]"
                    )

                    due_time = self.submit(
                        f"Due Time [{task.dueTime}]"
                    )

                    priority = self.submit(
                        f"Priority [{task.priority}]"
                    )

                    description = self.submit(
                        f"Description [{task.description}]"
                    )

                    if due_time == "-":
                        new_due_time = ""
                    else:
                        new_due_time = (
                            due_time or task.dueTime
                        )

                    if description == "-":
                        new_description = ""
                    else:
                        new_description = (
                            description or task.description
                        )

                    updated = Task(
                        task.ownerID,
                        title or task.title,
                        due_date or task.dueDate,
                        new_due_time,
                        priority or task.priority,
                        task.status,
                        new_description,
                        ID=task.ID
                    )

                    updated.validate()

                    if self._save_with_conflict_confirmation(
                        updated
                    ):
                        print("Task updated successfully.")


                # 4. Update task status

                elif choice == "4":

                    tasks = self.controller.get_records(
                        "task"
                    )

                    task = self._select_record(tasks)

                    if task is None:
                        continue

                    print(f"Current status: {task.status}")

                    print("1. To Do")
                    print("2. In Progress")
                    print("3. Done")
                    print("0. Cancel")

                    status_choice = self.submit(
                        "Select new status"
                    )

                    statuses = {
                        "1": "To Do",
                        "2": "In Progress",
                        "3": "Done"
                    }

                    if status_choice == "0":
                        continue

                    if status_choice not in statuses:
                        raise ValueError(
                            "Invalid task status"
                        )

                    task.updateStatus(
                        statuses[status_choice]
                    )

                    if self._save_with_conflict_confirmation(
                        task
                    ):
                        print(
                            "Task status updated successfully."
                        )


                # 5. Delete task

                elif choice == "5":

                    tasks = self.controller.get_records(
                        "task"
                    )

                    task = self._select_record(tasks)

                    if task is None:
                        continue

                    confirm = self.submit(
                        f"Delete '{task.title}'? (y/n)"
                    ).lower()

                    if confirm == "y":

                        deleted = self.controller.delete(
                            "tasks",
                            task.ID
                        )

                        if deleted:
                            print(
                                "Task deleted successfully."
                            )
                        else:
                            self.showWarning(
                                "Task could not be deleted."
                            )

                    else:
                        print("Deletion cancelled.")


                # Return to main menu

                elif choice == "0":

                    break

                else:

                    self.showWarning("Invalid choice.")

            except (ValueError, PermissionError) as e:

                self.showWarning(str(e))
    
    def _budgets_menu(self):

        while True:

            print("\n=== Budgets ===")
            print("1. Add Budget")
            print("2. View Budgets")
            print("3. Edit Budget")
            print("4. Delete Budget")
            print("0. Back")

            choice = self.submit("Choice")

            try:

                # 1. Add budget

                if choice == "1":

                    print(
                        "Categories: Overall, Food, Transport, "
                        "Education, Health, Entertainment, "
                        "Bills, Other"
                    )

                    category = self.submit(
                        "Category [Overall]"
                    ) or "Overall"

                    amount = self.submit(
                        "Budget Amount (EGP)"
                    )

                    start_date = self.submit(
                        "Start Date (YYYY-MM-DD or empty)"
                    )

                    end_date = self.submit(
                        "End Date (YYYY-MM-DD or empty)"
                    )

                    threshold = self.submit(
                        "Warning Threshold % [80]"
                    ) or "80"

                    budget = Budget(
                        self.controller.session.ownerID,
                        amount,
                        start_date,
                        end_date,
                        category,
                        int(threshold)
                    )

                    self.controller.save(budget)

                    print("Budget added successfully.")


                # 2. View budgets

                elif choice == "2":

                    budgets = self.controller.get_records(
                        "budget"
                    )

                    if not budgets:
                        print("No budgets found.")

                    for index, budget in enumerate(
                        budgets, 1
                    ):

                        print(f"\nBudget {index}")
                        print(f"Category: {budget.category}")

                        print(
                            f"Amount: "
                            f"{budget.amount:.2f} EGP"
                        )

                        print(
                            f"Start Date: "
                            f"{budget.startDate or 'Not specified'}"
                        )

                        print(
                            f"End Date: "
                            f"{budget.endDate or 'Not specified'}"
                        )

                        print(
                            f"Warning Threshold: "
                            f"{budget.threshold}%"
                        )

                        print(
                            f"Spent: "
                            f"{budget.spent:.2f} EGP"
                        )

                        print(
                            f"Remaining: "
                            f"{budget.remaining:.2f} EGP"
                        )

                        print(
                            f"Usage: "
                            f"{budget.usagePercentage():.1f}%"
                        )

                        print(f"Status: {budget.warning}")


                # 3. Edit budget

                elif choice == "3":

                    budgets = self.controller.get_records(
                        "budget"
                    )

                    budget = self._select_record(budgets)

                    if budget is None:
                        continue

                    print(
                        "Press Enter to keep existing values."
                    )

                    print(
                        "Enter '-' to clear optional dates."
                    )

                    print(
                        "Categories: Overall, Food, Transport, "
                        "Education, Health, Entertainment, "
                        "Bills, Other"
                    )

                    category = self.submit(
                        f"Category [{budget.category}]"
                    )

                    amount = self.submit(
                        f"Amount [{budget.amount}]"
                    )

                    start_date = self.submit(
                        f"Start Date [{budget.startDate}]"
                    )

                    end_date = self.submit(
                        f"End Date [{budget.endDate}]"
                    )

                    threshold = self.submit(
                        f"Threshold [{budget.threshold}]"
                    )

                    if start_date == "-":
                        new_start = ""
                    else:
                        new_start = (
                            start_date or budget.startDate
                        )

                    if end_date == "-":
                        new_end = ""
                    else:
                        new_end = (
                            end_date or budget.endDate
                        )

                    updated = Budget(
                        budget.ownerID,
                        amount or budget.amount,
                        new_start,
                        new_end,
                        category or budget.category,
                        int(threshold or budget.threshold),
                        ID=budget.ID
                    )

                    self.controller.save(updated)

                    print("Budget updated successfully.")


                # 4. Delete budget

                elif choice == "4":

                    budgets = self.controller.get_records(
                        "budget"
                    )

                    budget = self._select_record(budgets)

                    if budget is None:
                        continue

                    print(
                        "Deleting a budget will not delete "
                        "its associated expenses."
                    )

                    confirm = self.submit(
                        f"Delete '{budget.category}' budget? (y/n)"
                    ).lower()

                    if confirm == "y":

                        deleted = self.controller.delete(
                            "budgets",
                            budget.ID
                        )

                        if deleted:
                            print(
                                "Budget deleted successfully."
                            )
                        else:
                            self.showWarning(
                                "Budget could not be deleted."
                            )

                    else:
                        print("Deletion cancelled.")


                # Return to previous menu

                elif choice == "0":

                    break

                else:

                    self.showWarning("Invalid choice.")

            except (
                ValueError,
                PermissionError,
                InvalidOperation
            ) as e:

                self.showWarning(str(e))
    

    def _finance_menu(self):

        while True:

            print("\n=== Budgets & Expenses ===")
            print("1. Manage Budgets")
            print("2. Manage Expenses")
            print("0. Back")

            choice = self.submit("Choice")

            if choice == "1":

                self._budgets_menu()

            elif choice == "2":

                self._expenses_menu()

            elif choice == "0":

                break

            else:

                self.showWarning("Invalid choice.")
    def _expenses_menu(self):

        while True:

            print("\n=== Expenses ===")
            print("1. Add Expense")
            print("2. View Expenses")
            print("3. Edit Expense")
            print("4. Delete Expense")
            print("0. Back")

            choice = self.submit("Choice")

            try:

                # 1. Add expense

                if choice == "1":

                    print(
                        "Categories: Food, Transport, "
                        "Education, Health, Entertainment, "
                        "Bills, Other"
                    )

                    category = self.submit("Category")

                    amount = self.submit(
                        "Expense Amount (EGP)"
                    )

                    expense_date = self.submit(
                        f"Date [{date.today().isoformat()}]"
                    ) or date.today().isoformat()

                    description = self.submit(
                        "Description"
                    )

                    expense = Expense(
                        self.controller.session.ownerID,
                        amount,
                        expense_date,
                        category,
                        description
                    )

                    self.controller.save(expense)

                    print("Expense added successfully.")

                    self._show_budget_summary()


                # 2. View expenses

                elif choice == "2":

                    expenses = self.controller.get_records(
                        "expense"
                    )

                    if not expenses:
                        print("No expenses found.")

                    for index, expense in enumerate(
                        expenses, 1
                    ):

                        print(f"\nExpense {index}")
                        print(f"Category: {expense.category}")
                        print(f"Amount: {expense.amount:.2f} EGP")
                        print(f"Date: {expense.date}")
                        print(
                            f"Description: {expense.description}"
                        )

                    total = sum(
                        expense.amount
                        for expense in expenses
                    )

                    print(
                        f"\nTotal Expenses: {total:.2f} EGP"
                    )


                # 3. Edit expense

                elif choice == "3":

                    expenses = self.controller.get_records(
                        "expense"
                    )

                    expense = self._select_record(expenses)

                    if expense is None:
                        continue

                    print(
                        "Press Enter to keep existing values."
                    )

                    print(
                        "Enter '-' to clear the description."
                    )

                    print(
                        "Categories: Food, Transport, "
                        "Education, Health, Entertainment, "
                        "Bills, Other"
                    )

                    category = self.submit(
                        f"Category [{expense.category}]"
                    )

                    amount = self.submit(
                        f"Amount [{expense.amount}]"
                    )

                    expense_date = self.submit(
                        f"Date [{expense.date}]"
                    )

                    description = self.submit(
                        f"Description [{expense.description}]"
                    )

                    if description == "-":
                        new_description = ""
                    else:
                        new_description = (
                            description or expense.description
                        )

                    updated = Expense(
                        expense.ownerID,
                        amount or expense.amount,
                        expense_date or expense.date,
                        category or expense.category,
                        new_description,
                        ID=expense.ID
                    )

                    self.controller.save(updated)

                    print("Expense updated successfully.")

                    self._show_budget_summary()


                # 4. Delete expense

                elif choice == "4":

                    expenses = self.controller.get_records(
                        "expense"
                    )

                    expense = self._select_record(expenses)

                    if expense is None:
                        continue

                    confirm = self.submit(
                        f"Delete {expense.category} expense "
                        f"of {expense.amount:.2f} EGP? (y/n)"
                    ).lower()

                    if confirm == "y":

                        deleted = self.controller.delete(
                            "expenses",
                            expense.ID
                        )

                        if deleted:

                            print(
                                "Expense deleted successfully."
                            )

                            self._show_budget_summary()

                        else:

                            self.showWarning(
                                "Expense could not be deleted."
                            )

                    else:

                        print("Deletion cancelled.")


                # Return to finance menu

                elif choice == "0":

                    break

                else:

                    self.showWarning("Invalid choice.")

            except (
                ValueError,
                PermissionError,
                InvalidOperation
            ) as e:

                self.showWarning(str(e))
    
    def _show_budget_summary(self):

        budgets = self.controller.get_records("budget")

        today = date.today().isoformat()

        current_budgets = [
            budget for budget in budgets
            if (
                not budget.startDate
                or budget.startDate <= today
            )
            and (
                not budget.endDate
                or budget.endDate >= today
            )
        ]

        print("\n=== Updated Budget Summary ===")

        if not current_budgets:

            print("No current budgets found.")
            return

        for budget in current_budgets:

            print(f"\nCategory: {budget.category}")
            print(f"Budget: {budget.amount:.2f} EGP")
            print(f"Spent: {budget.spent:.2f} EGP")
            print(f"Remaining: {budget.remaining:.2f} EGP")
            print(f"Usage: {budget.usagePercentage():.1f}%")
            print(f"Status: {budget.warning}")

            if budget.warning == "Over Budget":

                self.showWarning(
                    f"{budget.category} budget exceeded!"
                )

            elif budget.warning == "Threshold Reached":

                self.showWarning(
                    f"{budget.category} budget has reached "
                    f"its warning threshold."
                )

