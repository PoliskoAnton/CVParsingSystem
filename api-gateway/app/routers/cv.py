from fastapi import APIRouter, UploadFile, File, HTTPException
from app.database.database import database
from app.models.cv_model import cv_table
from app.services.cv_service import save_cv

router = APIRouter()


@router.post("/upload")
async def upload_cv(file: UploadFile = File(...)):
    if file.content_type not in [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ]:
        raise HTTPException(status_code=400, detail="Only PDF or DOCX allowed")

    file_path = await save_cv(file)

    return {
        "status": "success",
        "filename": file.filename,
        "path": file_path
    }

@router.get("/all")
async def get_all_cvs():
    query = cv_table.select()
    rows = await database.fetch_all(query)

    if not rows:
        return {"message": "В базе пока нет CV"}

    cvs = [
        {
            "id": row["id"],
            "filename": row["filename"],
            "filepath": row["filepath"],
            "status": row["status"],
            "uploaded_at": row["uploaded_at"].isoformat()
        }
        for row in rows
    ]
    return {"cvs": cvs}
