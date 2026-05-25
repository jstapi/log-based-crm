from app.tasks.worker import celery_app

@celery_app.task
def send_verification_email(email: str, token: str):
    # TODO: integrate with email provider
    print(f"Verification email sent to {email} with token {token}")

@celery_app.task
def send_password_reset_email(email: str, token: str):
    print(f"Password reset email sent to {email} with token {token}")

@celery_app.task
def send_email_notification(deal_id: str):
    # TODO: implement actual email sending
    print(f"Sending email notification for deal {deal_id}")