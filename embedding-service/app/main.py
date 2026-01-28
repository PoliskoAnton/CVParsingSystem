import asyncio
import json
import redis.asyncio as redis
from config import settings
from embedder import get_embedding
from chunker import chunk_cv_by_sections
from chroma_client import store_cv_chunks


async def process_extracted_cv(data: dict):
    cv_id = data["cv_id"]
    text = data["text"]

    print(f"Processing CV {cv_id}...")

    # Chunk the CV by sections
    chunks = chunk_cv_by_sections(text)
    print(f"  Split into {len(chunks)} chunks: {[c['section'] for c in chunks]}")

    # Generate embeddings for each chunk
    embeddings = [get_embedding(chunk['text']) for chunk in chunks]

    # Store all chunks
    store_cv_chunks(cv_id, chunks, embeddings)

    print(f"  Stored {len(chunks)} embeddings for CV {cv_id}")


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
