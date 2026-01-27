import os
import json
from uuid import uuid4
from pathlib import Path
from fastapi import UploadFile
from app.database.database import database
from app.models.cv_model import cv_table, CVStatus
from app.redis_client import publish_event

# Use absolute path
UPLOAD_DIR = Path(__file__).parent.parent / "storage"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

async def save_cv(file: UploadFile):
    ext = file.filename.split(".")[-1]
    unique_name = f"{uuid4()}.{ext}"
    file_path = UPLOAD_DIR / unique_name

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    query = cv_table.insert().values(
        filename=file.filename,
        filepath=str(file_path),  # Convert Path to string
        status=CVStatus.UPLOADED,
        file_size=file.size
    )
    record_id = await database.execute(query)

    event = json.dumps({"cv_id": record_id, "filepath": str(file_path)})
    await publish_event("cv:uploaded", event)

    return str(file_path)

