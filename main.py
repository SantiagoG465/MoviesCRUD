from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from data.db.db_connection import create_db_tables
from data.db.seed import seed_database
from data.image_storage import IMAGES_DIR, IMAGES_URL
from routers import genres, movies, directors, web
from templating import BASE_DIR


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_tables()
    seed_database()
    yield


app = FastAPI(lifespan=lifespan, title="MoviesCRUD API")
app.mount(IMAGES_URL, StaticFiles(directory=IMAGES_DIR), name="images")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

app.include_router(genres.router)
app.include_router(movies.router)
app.include_router(directors.router)
app.include_router(web.router)
