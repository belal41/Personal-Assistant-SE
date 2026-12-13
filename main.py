from repository import LocalRepository
from models.session import Session
from controllers.assistant_controller import AssistantController
from views.assistant_view import AssistantView

if __name__ == "__main__":
    repo = LocalRepository()
    session = Session()
    controller = AssistantController(session, repo)
    view = AssistantView(controller)
    view.run()