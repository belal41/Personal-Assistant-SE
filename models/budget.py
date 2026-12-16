
from datetime import date
from decimal import Decimal, InvalidOperation
from models.owned_record import OwnedRecord


class Budget(OwnedRecord):

    CATEGORIES = (
        "Food", "Transport", "Education",
        "Health", "Entertainment", "Bills", "Other"
    )

    def __init__(
        self, ownerID, amount, startDate="",
        endDate="", category="Overall",
        threshold=80, ID=None
    ):
        super().__init__(ownerID, ID)

        try:
            self.amount = Decimal(str(amount))
        except InvalidOperation:
            raise ValueError("Invalid budget amount")

        self.startDate = startDate or ""
        self.endDate = endDate or ""
        self.category = category or "Overall"
        self.threshold = threshold

        self.spent = Decimal("0.00")
        self.remaining = self.amount
        self.warning = "Normal"

    def validate(self):
        if not self.amount.is_finite() or self.amount <= 0:
            raise ValueError("Budget must be positive")

        if self.amount != self.amount.quantize(
            Decimal("0.01")
        ):
            raise ValueError("Maximum two decimal places")

        if not 1 <= self.threshold <= 100:
            raise ValueError("Threshold must be 1-100")

        if self.category not in (
            "Overall",
        ) + self.CATEGORIES:
            raise ValueError("Invalid category")

        if bool(self.startDate) != bool(self.endDate):
            raise ValueError("Both period dates are required")

        if self.startDate and self.endDate:
            start = date.fromisoformat(self.startDate)
            end = date.fromisoformat(self.endDate)

            if start > end:
                raise ValueError("Invalid budget period")

        if self.category == "Overall" and not self.startDate:
            raise ValueError("Overall budget requires a period")

        return True

    def matches(self, expense):
        if not expense.belongsTo(self.ownerID):
            return False

        if self.category != "Overall":
            if expense.category != self.category:
                return False

        expense_date = date.fromisoformat(expense.date)

        if self.startDate:
            if expense_date < date.fromisoformat(self.startDate):
                return False

        if self.endDate:
            if expense_date > date.fromisoformat(self.endDate):
                return False

        return True

    def recalculate(self, expenses):
        self.spent = sum(
            (
                Decimal(str(e.amount))
                for e in expenses
                if self.matches(e)
            ),
            Decimal("0.00")
        )

        self.remaining = self.amount - self.spent
        self.warning = self.warningState()

        return self.remaining

    def usagePercentage(self):
        return self.spent / self.amount * 100

    def warningState(self):
        usage = self.usagePercentage()

        if usage > 100:
            return "Over Budget"

        if usage >= self.threshold:
            return "Threshold Reached"

        return "Normal"

    def overlaps(self, other):
        if self.ownerID != other.ownerID:
            return False

        if self.category != other.category:
            return False

        start1 = (
            date.fromisoformat(self.startDate)
            if self.startDate else date.min
        )
        end1 = (
            date.fromisoformat(self.endDate)
            if self.endDate else date.max
        )
        start2 = (
            date.fromisoformat(other.startDate)
            if other.startDate else date.min
        )
        end2 = (
            date.fromisoformat(other.endDate)
            if other.endDate else date.max
        )

        return start1 <= end2 and start2 <= end1

