import uuid
import hashlib
from datetime import date

class User:
    def __init__(self, name, email, passwordHash="", phone="", birthDate="", ID=None):
        self.ID = ID if ID else str(uuid.uuid4())
        self.name = name
        self.email = email
        self.passwordHash = passwordHash
        self.phone = phone
        self.birthDate = birthDate

    @staticmethod
    def _make_hash(password, salt=None):
        if salt is None:
            salt = uuid.uuid4().hex
        hashed = hashlib.sha256((salt + password).encode()).hexdigest()
        return f"{salt}:{hashed}"

    def register(self, password):
        if not self.name or self.name.strip() == "":
            raise ValueError("Name cannot be empty")
        if not self.email or "@" not in self.email:
            raise ValueError("Invalid email")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters")

        self.name = self.name.strip()
        self.email = self.email.strip().lower()
        self.passwordHash = self._make_hash(password)
        return self

    def verifyPassword(self, password):
        if ":" not in self.passwordHash:
            return False
        salt, stored_hash = self.passwordHash.split(":", 1)
        check = self._make_hash(password, salt)
        return check == self.passwordHash

    def updateProfile(self, name, email, phone, birthDate):
        if not name or name.strip() == "":
            raise ValueError("Name cannot be empty")
        if not email or "@" not in email:
            raise ValueError("Invalid email")
        self.name = name.strip()
        self.email = email.strip().lower()
        self.phone = phone.strip()
        self.birthDate = birthDate.strip()

    def changePassword(self, old_password, new_password):
        if not self.verifyPassword(old_password):
            return False
        if len(new_password) < 6:
            raise ValueError("New password must be at least 6 characters")
        self.passwordHash = self._make_hash(new_password)
        return True