from celery import Celery
from database import SessionLocal
from models import User
from orchestrator import workflow   

CREDIT_PER_REQUEST = 10

celery = Celery(
    "worker",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)

@celery.task
def run_ai_workflow(state):

    db = SessionLocal()

    try:

        result = workflow.invoke(state)

        if not result:
            db.rollback()
            return

        if not result.get("workflow_success"):
            db.rollback()
            return

        user = (
            db.query(User)
            .filter(User.id == result["user_id"])
            .first()
        )

        if not user:
            db.rollback()
            return

        if user.credit < CREDIT_PER_REQUEST:
            db.rollback()
            return

        user.credit -= CREDIT_PER_REQUEST

        db.commit()
        db.refresh(user)

    except Exception:

        db.rollback()
        raise

    finally:
        db.close()