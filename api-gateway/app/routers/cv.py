from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.cv_service import save_cv
from app.database.database import database
from app.models.cv_model import cv_table

router = APIRouter()

@router.post("/upload")
async def upload_cv(file: UploadFile = File(...)):
    if file.content_type not in ["application/pdf",
                                  "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
        raise HTTPException(status_code=400, detail="Only PDF or DOCX allowed")

    file_path = await save_cv(file)
    return {"status": "success", "filename": file.filename, "path": file_path}

@router.get("/all")
async def get_all_cvs():
    query = cv_table.select()
    rows = await database.fetch_all(query)
    if rows:
        return {"cvs": [dict(row._mapping) for row in rows]}
    return {"message": "No CVs in database"}

@router.get("/{cv_id}")
async def get_cv(cv_id: int):
    query = cv_table.select().where(cv_table.c.id == cv_id)
    row = await database.fetch_one(query)
    if row:
        return dict(row._mapping)
    raise HTTPException(status_code=404, detail="CV not found")

@router.get("/{cv_id}/status")
async def get_cv_status(cv_id: int):
    query = cv_table.select().where(cv_table.c.id == cv_id)
    row = await database.fetch_one(query)
    if row:
        return {"cv_id": cv_id, "status": row._mapping["status"]}
    raise HTTPException(status_code=404, detail="CV not found")
