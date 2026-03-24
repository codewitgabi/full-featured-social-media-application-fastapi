from fastapi import BackgroundTasks, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Dict
import asyncio
from api.v1.models.user import User
from api.v1.models.notification import Notification, NotificationStatus


class NotificationService:
    def __init__(self):

        self.user_event_queues: Dict[str, asyncio.Queue] = {}

    async def event_generator(self, user_id: str):
        if user_id not in self.user_event_queues:
            self.user_event_queues[user_id] = asyncio.Queue()

        while True:
            event = await self.user_event_queues[user_id].get()
            yield f"data: {event}"

    def notifications(self, user: User, db: Session):
        notifications = (
            db.query(Notification).filter(Notification.user_id == user.id).all()
        )

        return notifications

    def mark_notification_as_read(self, db: Session, notification_id: str, user: User):

        notification = (
            db.query(Notification)
            .filter(
                Notification.id == str(notification_id),
                Notification.user_id == str(user.id),
            )
            .first()
        )
        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"
            )

        notification.status = NotificationStatus.read
        db.commit()
        db.refresh(notification)
        return notification


notification_service = NotificationService()
