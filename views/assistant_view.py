from models.goal import Goal
from models.event import Event

class AssistantView:
    def __init__(self, controller):
        self.controller = controller

    def showWarning(self, message):
        print(f"\n[Warning] {message}")

    def showDashboard(self):
        print("\n=== Dashboard ===")
        data = self.controller.dashboard()
        if not data:
            print("Dashboard summary will be added by Person 2.")
        else:
            print(data)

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
                print("5. Appointments (Person 2)")
                print("6. Tasks (Person 2)")
                print("7. Budgets & Expenses (Person 2)")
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