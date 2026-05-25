from app.tasks.worker import celery_app
from app.core.events import DealWonEvent
from app.tasks.email import send_email_notification
from app.db.session import AsyncSessionLocal
from app.repositories.task import TaskRepository

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def trigger_automation(self, event_dict: dict):
    event = DealWonEvent(**event_dict)
    async def _run():
        async with AsyncSessionLocal() as session:
            # create onboarding task
            task_repo = TaskRepository(session)
            task = await task_repo.create({
                "title": "Onboarding",
                "assignee_id": None,
                "deal_id": event.deal_id,
                "due_date": None,
            })
            await session.commit()
            # send email
            send_email_notification.delay(event.deal_id)
    import asyncio
    asyncio.run(_run())