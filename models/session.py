class Session:
    def __init__(self):
        self.ownerID = None
        self.active = False

    def login(self, user, password):
        if user and user.verifyPassword(password):
            self.ownerID = user.ID
            self.active = True
            return True
        return False

    def logout(self):
        self.ownerID = None
        self.active = False

    def authorize(self):
        return self.active and self.ownerID is not None