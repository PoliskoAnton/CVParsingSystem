import os
from uuid import uuid4
from fastapi import UploadFile
from app.database.database import database
from app.models.cv_model import cv_table, CVStatus

UPLOAD_DIR = "app/storage/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

async def save_cv(file: UploadFile):
    ext = file.filename.split(".")[-1]
    unique_name = f"{uuid4()}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_name)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    query = cv_table.insert().values(
        filename=file.filename,
        filepath=file_path,
        status=CVStatus.UPLOADED,
        file_size=file.size
    )
    record_id = await database.execute(query)

    return file_path
