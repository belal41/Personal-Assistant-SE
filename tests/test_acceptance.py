
import pytest

from datetime import date, datetime, timedelta
from decimal import Decimal

from repository import LocalRepository
from models.session import Session
from models.appointment import Appointment
from models.task import Task
from models.budget import Budget
from models.expense import Expense
from models.goal import Goal
from models.event import Event

from controllers.assistant_controller import AssistantController


@pytest.fixture
def controller(tmp_path):

    repository = LocalRepository(
        str(tmp_path / "acceptance.db")
    )

    controller = AssistantController(
        Session(), repository
    )

    controller.register_user(
        "Acceptance Test User",
        "acceptance@example.com",
        "Test123456"
    )

    return controller


# FR5 - Appointment management

def test_fr5_appointment_management(controller):

    uid = controller.session.ownerID

    appointment = Appointment(
        uid,
        "University Lecture",
        "2027-01-10 10:00",
        "2027-01-10 11:00"
    )

    controller.save(appointment)

    records = controller.get_records("appointment")

    assert len(records) == 1
    assert records[0].title == "University Lecture"

    appointment.title = "Updated Lecture"

    controller.save(appointment)

    records = controller.get_records("appointment")

    assert len(records) == 1
    assert records[0].title == "Updated Lecture"

    assert controller.delete(
        "appointments", appointment.ID
    )

    assert controller.get_records("appointment") == []


# FR6 - Task management and overdue status

def test_fr6_task_management(controller):

    uid = controller.session.ownerID

    yesterday = date.today() - timedelta(days=1)

    task = Task(
        uid,
        "Submit Assignment",
        yesterday.isoformat()
    )

    controller.save(task)

    saved = controller.get_records("task")[0]

    assert saved.isOverdue()
    assert saved.displayStatus() == "Overdue"

    saved.updateStatus("Done")

    controller.save(saved)

    updated = controller.get_records("task")[0]

    assert updated.status == "Done"
    assert not updated.isOverdue()

    assert controller.delete("tasks", task.ID)

    assert controller.get_records("task") == []


# FR8 - Conflict detection and override

def test_fr8_conflict_detection(controller):

    uid = controller.session.ownerID

    first = Appointment(
        uid,
        "Lecture",
        "2027-01-10 10:00",
        "2027-01-10 11:00"
    )

    second = Appointment(
        uid,
        "Meeting",
        "2027-01-10 10:30",
        "2027-01-10 11:30"
    )

    controller.save(first)

    assert len(controller.checkConflicts(second)) == 1

    with pytest.raises(ValueError):
        controller.save(second)

    assert len(
        controller.get_records("appointment")
    ) == 1

    controller.save(
        second,
        allow_conflict=True
    )

    assert len(
        controller.get_records("appointment")
    ) == 2


# FR8 - Adjacent appointments are not conflicting

def test_fr8_adjacent_appointments(controller):

    uid = controller.session.ownerID

    first = Appointment(
        uid,
        "Lecture",
        "2027-01-10 10:00",
        "2027-01-10 11:00"
    )

    second = Appointment(
        uid,
        "Lab",
        "2027-01-10 11:00",
        "2027-01-10 12:00"
    )

    controller.save(first)

    assert controller.checkConflicts(second) == []

    controller.save(second)

    assert len(
        controller.get_records("appointment")
    ) == 2


# FR8 - Appointment and task conflict

def test_fr8_task_appointment_conflict(controller):

    uid = controller.session.ownerID

    appointment = Appointment(
        uid,
        "Lecture",
        "2027-01-10 10:00",
        "2027-01-10 11:00"
    )

    controller.save(appointment)

    task = Task(
        uid,
        "Submit Assignment",
        "2027-01-10",
        "10:30"
    )

    with pytest.raises(ValueError):
        controller.save(task)

    controller.save(task, allow_conflict=True)

    assert len(controller.get_records("task")) == 1

    task.updateStatus("Done")

    assert controller.checkConflicts(task) == []


# FR11 - Budget management

def test_fr11_budget_management(controller):

    uid = controller.session.ownerID

    budget = Budget(
        uid,
        1000,
        category="Food"
    )

    controller.save(budget)

    assert len(controller.get_records("budget")) == 1

    duplicate = Budget(
        uid,
        2000,
        category="Food"
    )

    with pytest.raises(ValueError):
        controller.save(duplicate)

    budget.amount = Decimal("1500.00")

    controller.save(budget)

    records = controller.get_records("budget")

    assert len(records) == 1
    assert records[0].amount == Decimal("1500.00")

    assert controller.delete("budgets", budget.ID)

    assert controller.get_records("budget") == []


# FR12 - Expense management

def test_fr12_expense_management(controller):

    uid = controller.session.ownerID

    expense = Expense(
        uid,
        250,
        date.today().isoformat(),
        "Food",
        "Groceries"
    )

    controller.save(expense)

    records = controller.get_records("expense")

    assert len(records) == 1
    assert records[0].amount == 250

    expense.amount = Decimal("300.00")

    controller.save(expense)

    records = controller.get_records("expense")

    assert len(records) == 1
    assert records[0].amount == 300

    assert controller.delete("expenses", expense.ID)

    assert controller.get_records("expense") == []


# FR13 - Complete budget recalculation scenario

def test_fr13_budget_recalculation(controller):

    uid = controller.session.ownerID

    today = date.today().isoformat()

    budget = Budget(
        uid,
        1000,
        category="Food",
        threshold=80
    )

    controller.save(budget)

    expense1 = Expense(uid, 800, today, "Food")
    expense2 = Expense(uid, 300, today, "Food")

    controller.save(expense1)

    current = controller.get_records("budget")[0]

    assert current.spent == 800
    assert current.remaining == 200
    assert current.warning == "Threshold Reached"

    controller.save(expense2)

    current = controller.get_records("budget")[0]

    assert current.spent == 1100
    assert current.remaining == -100
    assert current.warning == "Over Budget"

    expense2.category = "Bills"

    controller.save(expense2)

    current = controller.get_records("budget")[0]

    assert current.spent == 800
    assert current.warning == "Threshold Reached"

    controller.delete("expenses", expense1.ID)

    current = controller.get_records("budget")[0]

    assert current.spent == 0
    assert current.remaining == 1000
    assert current.warning == "Normal"


# FR14 - Integrated dashboard

def test_fr14_dashboard(controller):

    uid = controller.session.ownerID

    today = date.today()
    tomorrow = today + timedelta(days=1)
    yesterday = today - timedelta(days=1)

    controller.save(
        Appointment(
            uid,
            "Lecture",
            f"{tomorrow} 10:00",
            f"{tomorrow} 11:00"
        )
    )

    controller.save(
        Event(
            uid,
            "Project Meeting",
            f"{tomorrow} 12:00",
            f"{tomorrow} 13:00"
        )
    )

    controller.save(
        Task(
            uid,
            "Overdue Assignment",
            yesterday.isoformat()
        )
    )

    controller.save(
        Goal(
            uid,
            "Complete Python Course",
            tomorrow.isoformat(),
            progress=60
        )
    )

    controller.save(
        Budget(uid, 1000, category="Food")
    )

    data = controller.dashboard()

    assert len(data["upcoming"]) == 2
    assert len(data["tasks"]) == 1
    assert data["tasks"][0].isOverdue()
    assert len(data["goals"]) == 1
    assert len(data["budgets"]) == 1


# FR14 - Dashboard filters

def test_fr14_dashboard_filters(controller):

    uid = controller.session.ownerID

    today = date.today().isoformat()

    controller.save(
        Goal(uid, "Active Goal", today)
    )

    controller.save(
        Goal(
            uid,
            "Completed Goal",
            today,
            progress=100,
            status="Completed"
        )
    )

    controller.save(
        Budget(uid, 1000, category="Food")
    )

    controller.save(
        Budget(uid, 500, category="Bills")
    )

    filtered = controller.dashboard(
        goal_status="Completed",
        finance_category="Food"
    )

    assert len(filtered["goals"]) == 1
    assert filtered["goals"][0].status == "Completed"

    assert len(filtered["budgets"]) == 1
    assert filtered["budgets"][0].category == "Food"

    reset = controller.dashboard()

    assert len(reset["goals"]) == 1
    assert reset["goals"][0].status == "In Progress"
    assert len(reset["budgets"]) == 2