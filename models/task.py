
from datetime import datetime, date, time
from models.owned_record import OwnedRecord


class Task(OwnedRecord):

    PRIORITIES = ("High", "Medium", "Low")
    STATUSES = ("To Do", "In Progress", "Done")

    def __init__(
        self, ownerID, title, dueDate,
        dueTime="", priority="Medium",
        status="To Do", description="", ID=None
    ):
        super().__init__(ownerID, ID)

        self.title = title
        self.dueDate = dueDate
        self.dueTime = dueTime
        self.priority = priority
        self.status = status
        self.description = description

    def validate(self):
        if not self.title.strip():
            raise ValueError("Title cannot be empty")

        date.fromisoformat(self.dueDate)

        if self.dueTime:
            datetime.strptime(self.dueTime, "%H:%M")

        if self.priority not in self.PRIORITIES:
            raise ValueError("Invalid priority")

        if self.status not in self.STATUSES:
            raise ValueError("Invalid task status")

        return True

    def dueDateTime(self):
        due_date = date.fromisoformat(self.dueDate)

        if self.dueTime:
            due_time = datetime.strptime(
                self.dueTime, "%H:%M"
            ).time()
        else:
            due_time = time(23, 59, 59)

        return datetime.combine(due_date, due_time)

    def isOverdue(self, now=None):
        now = now or datetime.now()

        return (
            self.status != "Done"
            and now > self.dueDateTime()
        )

    def displayStatus(self):
        if self.isOverdue():
            return "Overdue"

        return self.status

    def updateStatus(self, new_status):
        if new_status not in self.STATUSES:
            raise ValueError("Invalid task status")

        self.status = new_status
