from sqlalchemy import MetaData
from databases import Database
from app.config import settings

DATABASE_URL=settings.database_url
metadata = MetaData()
database = Database(DATABASE_URL)

