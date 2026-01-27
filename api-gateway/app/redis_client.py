import redis.asyncio as redis
from app.config import settings

redis_client = redis.from_url(settings.redis_url)

async def publish_event(channel: str, message: str):
    await redis_client.publish(channel, message)