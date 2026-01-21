import os
from fastapi import UploadFile
from uuid import uuid4

UPLOAD_DIR = "app/storage/uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)

async def save_cv(file: UploadFile) -> str:

    ext = file.filename.split(".")[-1]
    filename = f"{uuid4()}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return file_path
