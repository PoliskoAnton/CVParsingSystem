from fastapi import APIRouter, UploadFile, File, HTTPException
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
