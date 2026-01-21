# app/main.py
from fastapi import FastAPI
from app.routers import cv

app = FastAPI(title="CV Parsing System")

app.include_router(cv.router, prefix="/cv", tags=["CV"])
