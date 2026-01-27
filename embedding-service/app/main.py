import asyncio
import json
import redis.asyncio as redis
from config import settings
from embedder import get_embedding
from chroma_client import store_embedding


async def process_extracted_cv(data: dict):
    cv_id = data["cv_id"]
    text = data["text"]

    print(f"Generating embedding for CV {cv_id}...")

    # Generate embedding
    embedding = get_embedding(text)

    # Store in ChromaDB
    store_embedding(cv_id, text, embedding)

    print(f"Stored embedding for CV {cv_id} ({len(embedding)} dimensions)")


async def main():
    print("Embedding Service started. Listening for cv:extracted events...")

    redis_client = redis.from_url(settings.redis_url)
    pubsub = redis_client.pubsub()
    await pubsub.subscribe("cv:extracted")

    async for message in pubsub.listen():
        if message["type"] == "message":
            data = json.loads(message["data"])
            await process_extracted_cv(data)


if __name__ == "__main__":
    asyncio.run(main())
