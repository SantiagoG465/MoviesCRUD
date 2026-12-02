from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlmodel import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from data.db.db_connection import create_db_tables, engine
from data.db.seed import seed_database
from data.image_storage import IMAGES_DIR, IMAGES_URL
from routers import genres, movies, directors, web
from templating import BASE_DIR, templates


_initialized = False


def _ensure_initialized() -> None:
    global _initialized
    if not _initialized:
        create_db_tables()
        seed_database()
        _initialized = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    _ensure_initialized()
    yield


app = FastAPI(lifespan=lifespan, title="MoviesCRUD API")
app.mount(IMAGES_URL, StaticFiles(directory=IMAGES_DIR), name="images")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.middleware("http")
async def init_db_middleware(request: Request, call_next):
    _ensure_initialized()
    return await call_next(request)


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


@app.get("/health", tags=["Health"])
async def health_check():
    with Session(engine) as session:
        session.exec(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return Response(status_code=204)


app.include_router(genres.router)
app.include_router(movies.router)
app.include_router(directors.router)
app.include_router(web.router)
