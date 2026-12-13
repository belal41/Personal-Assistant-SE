import uuid

class OwnedRecord:
    def __init__(self, ownerID, ID=None):
        self.ID = ID if ID else str(uuid.uuid4())
        self.ownerID = ownerID

    def belongsTo(self, user_id):
        return self.ownerID == user_id