from sqlalchemy.orm import Session
from app.db.database import AsyncSessionLocal


def get_db():
    db = AsyncSessionLocal()
    try:
        yield db
    finally:
        db.close()
