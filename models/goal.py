from models.owned_record import OwnedRecord

class Goal(OwnedRecord):
    def __init__(self, ownerID, title, targetDate, progress=0, status="In Progress", ID=None):
        super().__init__(ownerID, ID)
        self.title = title
        self.targetDate = targetDate
        self.progress = progress
        self.status = status

    def updateProgress(self, new_progress):
        if new_progress < 0 or new_progress > 100:
            raise ValueError("Progress must be between 0 and 100")
        self.progress = new_progress
        if new_progress == 100:
            self.complete()
        elif self.status != "Abandoned":
            self.status = "In Progress"

    def complete(self):
        self.progress = 100
        self.status = "Completed"
        return True

    def abandon(self):
        self.status = "Abandoned"