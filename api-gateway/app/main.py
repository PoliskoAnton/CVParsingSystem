from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import cv
from app.database.database import database, metadata, engine

# Создаём таблицы перед запуском сервера
metadata.create_all(engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    yield
    await database.disconnect()

app = FastAPI(title="CV Ingestion API", lifespan=lifespan)

app.include_router(cv.router, prefix="/cv", tags=["CV"])
