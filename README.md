# Personal Assistant Application

Desktop Personal Assistant prototype built with Python and SQLite for the Software Engineering course project (Phase 3) at the Faculty of Computers and Artificial Intelligence, Cairo University, designed to help university
students and staff manage their daily activities, academic goals,
appointments, tasks, events, budgets and expenses.

## Team Members
- **Belal Bakry Ahmed** (20231038)
- **Bassam** (20230088)

**Teaching Assistant:** Eng. Randa Ayman

## Main Features
- **User Account & Profile:** Registration, login/logout session handling, salted SHA-256 password hashing, profile editing, and password change.
- **Goals Management:** Create personal goals, track progress percentage, mark as completed or abandoned.
- **Events & Reminders:** Schedule events with time validation and automatic login reminders.
- **Appointments & Tasks:** Manage schedules with time-overlap conflict detection and task status tracking.
- **Budgets & Expenses:** Track spending per category/period with budget threshold warnings.
- **Dashboard:** Summary view of upcoming items, active goals, and budget status.

## Project Structure
```text
PersonalAssistant/
├── main.py                  # Application entry point
├── repository.py            # LocalRepository (SQLite database operations)
├── models/                  # Domain models (OwnedRecord, User, Session, TimedItem, Event, Reminder, Goal, Appointment, Task, Budget, Expense)
├── controllers/             # AssistantController (application business logic)
├── views/                   # AssistantView (console user interface)
└── tests/                   # Automated acceptance tests using pytest
## Technologies

- Python
- SQLite
- Pytest
- Git and GitHub

## Architecture

The application follows the Model-View-Controller (MVC)
architecture and applies object-oriented programming principles.

- Models: Data entities and business rules.
- Views: Console-based user interface.
- Controllers: Application logic and coordination.
- Repository: Database operations and persistence.

## Installation

Clone the repository:

    git clone https://github.com/belal41/Personal-Assistant-SE.git

Navigate to the project directory:

    cd Personal-Assistant-SE

Create a virtual environment:

    python -m venv .venv

Activate the virtual environment on Windows:

    .venv\Scripts\Activate.ps1

Install dependencies:

    python -m pip install -r requirements.txt

## Run the Application

    python main.py

## Run Automated Acceptance Tests

    python -m pytest tests/ -v

## Database

The application uses SQLite for local data persistence.
The database is created automatically on the first run.
