
from datetime import date as Date
from decimal import Decimal, InvalidOperation
from models.owned_record import OwnedRecord


class Expense(OwnedRecord):

    CATEGORIES = (
        "Food", "Transport", "Education",
        "Health", "Entertainment", "Bills", "Other"
    )

    def __init__(
        self, ownerID, amount, date,
        category, description="", ID=None
    ):
        super().__init__(ownerID, ID)

        try:
            self.amount = Decimal(str(amount))
        except InvalidOperation:
            raise ValueError("Invalid expense amount")

        self.date = date
        self.category = category
        self.description = description

    def validate(self):
        if not self.amount.is_finite() or self.amount <= 0:
            raise ValueError("Expense must be positive")

        if self.amount != self.amount.quantize(
            Decimal("0.01")
        ):
            raise ValueError("Maximum two decimal places")

        expense_date = Date.fromisoformat(self.date)

        if expense_date > Date.today():
            raise ValueError("Expense date cannot be in the future")

        if self.category not in self.CATEGORIES:
            raise ValueError("Invalid expense category")

        if len(self.description) > 200:
            raise ValueError(
                "Description cannot exceed 200 characters"
            )

        return True

