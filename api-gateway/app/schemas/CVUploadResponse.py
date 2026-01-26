from pydantic import BaseModel

class CVUploadResponse(BaseModel):
    status: str
    filename: str
    path: str
    size: float
