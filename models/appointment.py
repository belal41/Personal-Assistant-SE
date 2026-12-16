
from models.timed_item import TimedItem


class Appointment(TimedItem):
    def __init__(
        self, ownerID, title, start, end,
        location="", notes="", ID=None
    ):
        super().__init__(
            ownerID, title, start, end,
            location, notes, ID
        )
