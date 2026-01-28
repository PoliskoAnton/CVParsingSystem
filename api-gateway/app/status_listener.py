import asyncio
import json
import redis.asyncio as redis
from app.config import settings
from app.database.database import database
from app.models.cv_model import cv_table, CVStatus


async def update_cv_status(cv_id: int, status: str):
    """Update CV status in database."""
    status_enum = CVStatus(status)
    query = cv_table.update().where(cv_table.c.id == cv_id).values(status=status_enum)
    await database.execute(query)
    print(f"Updated CV {cv_id} status to {status}")


async def listen_for_status_updates():
    """Listen for cv:status events and update database."""
    print("Status listener started. Listening for cv:status events...")

    redis_client = redis.from_url(settings.redis_url)
    pubsub = redis_client.pubsub()
    await pubsub.subscribe("cv:status")

    async for message in pubsub.listen():
        if message["type"] == "message":
            try:
                data = json.loads(message["data"])
                cv_id = data["cv_id"]
                status = data["status"]
                await update_cv_status(cv_id, status)
            except Exception as e:
                print(f"Error processing status update: {e}")
