import asyncio
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import cv, search
from app.database.database import database
from app.status_listener import listen_for_status_updates


@asynccontextmanager
async def lifespan(app: FastAPI):
    await database.connect()
    # Start status listener as background task
    status_task = asyncio.create_task(listen_for_status_updates())
    yield
    status_task.cancel()
    await database.disconnect()


app = FastAPI(title="CV Ingestion API", lifespan=lifespan)

app.include_router(cv.router, prefix="/cv", tags=["CV"])
app.include_router(search.router, prefix="/search", tags=["Search"])
