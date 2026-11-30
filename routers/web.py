from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from data.db.operations.director_db import show_active_directors_db
from data.db.operations.genre_db import show_all_genres_db
from data.db.operations.movie_db import show_all_movies_db
from templating import templates

router = APIRouter(tags=["Web"])


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "title": "Inicio",
            "movies_count": len(show_all_movies_db()),
            "directors_count": len(show_active_directors_db()),
            "genres_count": len(show_all_genres_db()),
        },
    )
