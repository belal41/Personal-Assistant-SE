from models.user import User
from models.goal import Goal
from models.event import Event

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

    def save(self, record):
        if not self.session.authorize():
            raise PermissionError("User not logged in")
        if isinstance(record, Event) and not record.validInterval():
            raise ValueError("Invalid event interval (end time must be after start time)")
        self.repository.save(record)
        return True

    def delete(self, table_name, record_id):
        if not self.session.authorize():
            raise PermissionError("User not logged in")
        return self.repository.delete(table_name, record_id, self.session.ownerID)

    def get_records(self, record_type):
        if not self.session.authorize():
            return []
        return self.repository.list(record_type, self.session.ownerID)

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

    # --- Methods for Person 2 ---
    def checkConflicts(self, item):
        pass

    def refreshBudgets(self):
        pass

    def dashboard(self):
        return {}