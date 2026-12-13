from datetime import datetime

class Reminder:
    def __init__(self, trigger, delivered=False):
        self.trigger = trigger
        self.delivered = bool(delivered)

    def isDue(self):
        if self.delivered or not self.trigger:
            return False
        trigger_dt = datetime.strptime(self.trigger, "%Y-%m-%d %H:%M")
        return datetime.now() >= trigger_dt

    def markDelivered(self):
        self.delivered = True