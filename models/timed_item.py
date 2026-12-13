from datetime import datetime
from models.owned_record import OwnedRecord

class TimedItem(OwnedRecord):
    def __init__(self, ownerID, title, start, end, location="", notes="", ID=None):
        super().__init__(ownerID, ID)
        self.title = title
        self.start = start
        self.end = end
        self.location = location
        self.notes = notes

    def validInterval(self):
        if not self.title or self.title.strip() == "":
            return False
        start_dt = datetime.strptime(self.start, "%Y-%m-%d %H:%M")
        end_dt = datetime.strptime(self.end, "%Y-%m-%d %H:%M")
        return start_dt < end_dt

    def overlaps(self, other):
        s1 = datetime.strptime(self.start, "%Y-%m-%d %H:%M")
        e1 = datetime.strptime(self.end, "%Y-%m-%d %H:%M")
        s2 = datetime.strptime(other.start, "%Y-%m-%d %H:%M")
        e2 = datetime.strptime(other.end, "%Y-%m-%d %H:%M")
        return s1 < e2 and s2 < e1