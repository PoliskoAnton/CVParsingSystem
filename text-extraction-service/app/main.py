import asyncio
import json
import redis.asyncio as redis
from config import settings
from extractors import extract_text_from_pdf, extract_text_from_docx

async def process_cv(data: dict):
    cv_id = data["cv_id"]
    filepath = data["filepath"]

    print(f"Processing CV {cv_id}: {filepath}")

    # Extract text based on file type
    if filepath.endswith(".pdf"):
        text = extract_text_from_pdf(filepath)
    elif filepath.endswith(".docx"):
        text = extract_text_from_docx(filepath)
    else:
        print(f"Unsupported file type: {filepath}")
        return

    print(f"Extracted {len(text)} characters from CV {cv_id}")

    # Publish extracted text to next service
    redis_client = redis.from_url(settings.redis_url)
    event = json.dumps({"cv_id": cv_id, "text": text})
    await redis_client.publish("cv:extracted", event)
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
