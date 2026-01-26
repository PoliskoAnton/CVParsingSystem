# app/models/cv_model.py
from sqlalchemy import Table, Column, Integer, String, DateTime, Enum, func, Float
import enum
from app.database.database import metadata  # используем единый metadata

# Enum для статуса CV
class CVStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PROCESSED = "processed"
    ERROR = "error"

# Таблица CV
cv_table = Table(
    "cv",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("filename", String, nullable=False),
    Column("filepath", String, nullable=False),
    Column("status", Enum(CVStatus), default=CVStatus.UPLOADED, nullable=False),
    Column("uploaded_at", DateTime, server_default=func.current_timestamp(), nullable=False),
    Column("file_size", Float, nullable=False)
)
