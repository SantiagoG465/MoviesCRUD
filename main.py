from contextlib import asynccontextmanager
from fastapi import FastAPI

from data.db.db_connection import create_db_tables
from routers import genres, movies, directors


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_tables()
    yield


app = FastAPI(lifespan=lifespan, title="MoviesCRUD API")

app.include_router(genres.router)
app.include_router(movies.router)
app.include_router(directors.router)


@app.get("/", tags=["Root"])
async def root():
    return {"message": "Welcome to Movies API 🎬"}
