from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from data.db.db_connection import create_db_tables
from data.db.seed import seed_database
from data.image_storage import IMAGES_DIR, IMAGES_URL
from routers import genres, movies, directors, web
from templating import BASE_DIR, templates


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_tables()
    seed_database()
    yield


app = FastAPI(lifespan=lifespan, title="MoviesCRUD API")
app.mount(IMAGES_URL, StaticFiles(directory=IMAGES_DIR), name="images")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    accept = request.headers.get("accept", "")
    if "text/html" in accept and not request.url.path.startswith(("/docs", "/redoc", "/openapi.json")):
        return templates.TemplateResponse(
            request,
            "error.html",
            {
                "title": f"Error {exc.status_code}",
                "status_code": exc.status_code,
                "detail": exc.detail,
            },
            status_code=exc.status_code,
        )
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


app.include_router(genres.router)
app.include_router(movies.router)
app.include_router(directors.router)
app.include_router(web.router)
