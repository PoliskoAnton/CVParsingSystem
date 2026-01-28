import asyncio
import json
import redis.asyncio as redis
from config import settings
from embedder import get_embedding
from chunker import chunk_cv_by_sections
from chroma_client import store_cv_chunks


async def publish_status(redis_client, cv_id: int, status: str):
    """Publish status update event."""
    event = json.dumps({"cv_id": cv_id, "status": status})
    await redis_client.publish("cv:status", event)


async def process_extracted_cv(data: dict):
    cv_id = data["cv_id"]
    text = data["text"]

    redis_client = redis.from_url(settings.redis_url)

    print(f"Processing CV {cv_id}...")

    try:
        # Chunk the CV by sections
        chunks = chunk_cv_by_sections(text)
        print(f"  Split into {len(chunks)} chunks: {[c['section'] for c in chunks]}")

        # Generate embeddings for each chunk
        embeddings = [get_embedding(chunk['text']) for chunk in chunks]

        # Store all chunks
        store_cv_chunks(cv_id, chunks, embeddings)

        print(f"  Stored {len(chunks)} embeddings for CV {cv_id}")

        # Update status to PROCESSED
        await publish_status(redis_client, cv_id, "processed")

    except Exception as e:
        print(f"Error embedding CV {cv_id}: {e}")
        await publish_status(redis_client, cv_id, "error")

    await redis_client.aclose()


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
