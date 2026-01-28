from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import cv, search
from app.database.database import database

@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    yield
    await database.disconnect()

app = FastAPI(title="CV Ingestion API", lifespan=lifespan)

app.include_router(cv.router, prefix="/cv", tags=["CV"])
app.include_router(search.router, prefix="/search", tags=["Search"])
