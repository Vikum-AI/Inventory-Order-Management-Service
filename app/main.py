from fastapi import FastAPI
from app.routers import product, order

from app.db.database import Base, engine

app = FastAPI()

app.include_router(product.router)
app.include_router(order.router)

Base.metadata.create_all(bind=engine)
