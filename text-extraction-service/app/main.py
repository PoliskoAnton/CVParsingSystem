import asyncio
import json
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

import redis.asyncio as redis
from config import settings
from extractors import extract_text_from_pdf, extract_text_from_docx

async def publish_status(redis_client, cv_id: int, status: str):
    """Publish status update event."""
    event = json.dumps({"cv_id": cv_id, "status": status})
    await redis_client.publish("cv:status", event)


async def process_cv(data: dict):
    cv_id = data["cv_id"]
    filepath = data["filepath"]

    redis_client = redis.from_url(settings.redis_url)

    print(f"Processing CV {cv_id}: {filepath}")

    # Update status to PROCESSING
    await publish_status(redis_client, cv_id, "processing")

    # Extract text based on file type
    try:
        if filepath.endswith(".pdf"):
            text = extract_text_from_pdf(filepath)
        elif filepath.endswith(".docx"):
            text = extract_text_from_docx(filepath)
        else:
            print(f"Unsupported file type: {filepath}")
            await publish_status(redis_client, cv_id, "error")
            await redis_client.aclose()
            return

        print(f"Extracted {len(text)} characters from CV {cv_id}")

        # Publish extracted text to next service
        event = json.dumps({"cv_id": cv_id, "text": text})
        await redis_client.publish("cv:extracted", event)

    except Exception as e:
        print(f"Error processing CV {cv_id}: {e}")
        await publish_status(redis_client, cv_id, "error")

    await redis_client.aclose()


async def main():
    print("Text Extraction Service started. Listening for cv:uploaded events...")

    redis_client = redis.from_url(settings.redis_url)
    pubsub = redis_client.pubsub()
    await pubsub.subscribe("cv:uploaded")

    async for message in pubsub.listen():
        if message["type"] == "message":
            data = json.loads(message["data"])
            await process_cv(data)


if __name__ == "__main__":
    asyncio.run(main())
