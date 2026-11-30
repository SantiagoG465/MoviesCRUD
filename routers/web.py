from typing import Optional
from urllib.parse import quote
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError

from data.db.operations.director_db import (
    create_director_db,
    deactivate_director_db,
    show_active_directors_db,
    show_all_directors_db,
    show_inactive_directors_db,
)
from data.db.operations.genre_db import (
    create_genre_db,
    delete_one_genre_db,
    show_all_genres_db,
)
from data.db.operations.movie_db import show_all_movies_db
from data.image_storage import save_image
from models.director import DirectorBase
from models.genre import GenreBase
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


@router.get("/web/genres", response_class=HTMLResponse)
async def genres_list_page(request: Request, error: Optional[str] = None):
    return templates.TemplateResponse(
        request,
        "genres/list.html",
        {
            "title": "Géneros",
            "genres": show_all_genres_db(),
            "error": error,
        },
    )


@router.get("/web/genres/new", response_class=HTMLResponse)
async def new_genre_page(request: Request):
    return templates.TemplateResponse(
        request,
        "genres/new_genre.html",
        {"title": "Nuevo Género"},
    )


@router.post("/web/genres/new", response_class=HTMLResponse)
async def create_genre_from_form(request: Request, name: str = Form(...)):
    try:
        genre_data = GenreBase(name=name.strip())
        create_genre_db(genre_data)
        return RedirectResponse(url="/web/genres", status_code=303)
    except (ValueError, ValidationError) as e:
        return templates.TemplateResponse(
            request,
            "genres/new_genre.html",
            {"title": "Nuevo Género", "error": str(e), "name": name},
            status_code=400,
        )


@router.post("/web/genres/{genre_id}/delete")
async def delete_genre_from_form(genre_id: int):
    try:
        delete_one_genre_db(genre_id)
        return RedirectResponse(url="/web/genres", status_code=303)
    except ValueError as e:
        return RedirectResponse(url=f"/web/genres?error={quote(str(e))}", status_code=303)


@router.get("/web/directors", response_class=HTMLResponse)
async def directors_list_page(
    request: Request,
    status: str = "all",
    q: Optional[str] = None,
):
    if status == "active":
        directors = show_active_directors_db()
    elif status == "inactive":
        directors = show_inactive_directors_db()
    else:
        status = "all"
        directors = show_all_directors_db()

    if q and q.strip():
        needle = q.strip().lower()
        directors = [d for d in directors if needle in d.name.lower()]

    return templates.TemplateResponse(
        request,
        "directors/list.html",
        {
            "title": "Directores",
            "directors": directors,
            "current_status": status,
            "q": q,
        },
    )


@router.get("/web/directors/new", response_class=HTMLResponse)
async def new_director_page(request: Request):
    return templates.TemplateResponse(
        request,
        "directors/new_director.html",
        {"title": "Nuevo Director"},
    )


@router.post("/web/directors/new", response_class=HTMLResponse)
async def create_director_from_form(
    request: Request,
    name: str = Form(...),
    nationality: str = Form(...),
    image: Optional[UploadFile] = File(None),
):
    try:
        image_url = save_image(image, "directors") if image and image.filename else None
        director_data = DirectorBase(
            name=name.strip(),
            nationality=nationality.strip(),
            image_url=image_url,
        )
        create_director_db(director_data)
        return RedirectResponse(url="/web/directors", status_code=303)
    except (ValueError, ValidationError, HTTPException) as e:
        detail = e.detail if isinstance(e, HTTPException) else str(e)
        return templates.TemplateResponse(
            request,
            "directors/new_director.html",
            {
                "title": "Nuevo Director",
                "error": detail,
                "name": name,
                "nationality": nationality,
            },
            status_code=400,
        )


@router.post("/web/directors/{director_id}/deactivate")
async def deactivate_director_from_form(director_id: int):
    deactivate_director_db(director_id)
    return RedirectResponse(url="/web/directors", status_code=303)
