import os
from databases import Database
from sqlalchemy import MetaData, create_engine

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'cv_system.db')}"

metadata = MetaData()
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
database = Database(DATABASE_URL)
