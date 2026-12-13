from models.timed_item import TimedItem
from models.reminder import Reminder

class Event(TimedItem):
    def __init__(self, ownerID, title, start, end, location="", notes="", reminder=None, ID=None):
        super().__init__(ownerID, title, start, end, location, notes, ID)
        self.reminder = reminder

    def configureReminder(self, trigger_time):
        if trigger_time:
            self.reminder = Reminder(trigger_time, delivered=False)
        else:
            self.reminder = None