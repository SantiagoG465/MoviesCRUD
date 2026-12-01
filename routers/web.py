from typing import Optional
from urllib.parse import quote
from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError

from data.db.operations.director_db import (
    create_director_db,
    deactivate_director_db,
    find_one_director_db,
    show_active_directors_db,
    show_all_directors_db,
    show_inactive_directors_db,
)
from data.db.operations.genre_db import (
    create_genre_db,
    delete_one_genre_db,
    find_one_genre_db,
    show_all_genres_db,
)
from data.db.operations.movie_db import (
    create_movie_db,
    delete_one_movie_db,
    find_one_movie_db,
    show_all_movies_db,
    update_one_movie_db,
)
from data.image_storage import save_image
from enums.age_rating import AgeRating
from models.director import DirectorBase
from models.genre import GenreBase
from models.movie import MovieBase, MovieUpdate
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


@router.get("/web/movies", response_class=HTMLResponse)
async def movies_list_page(
    request: Request,
    genre_id: Optional[str] = None,
    watched: str = "all",
    q: Optional[str] = None,
):
    movies = show_all_movies_db()
    selected_genre_id: Optional[int] = int(genre_id) if genre_id and genre_id.isdigit() else None

    if selected_genre_id is not None:
        movies = [m for m in movies if m.genre_id == selected_genre_id]

    if watched == "true":
        movies = [m for m in movies if m.watched]
    elif watched == "false":
        movies = [m for m in movies if not m.watched]
    else:
        watched = "all"

    if q and q.strip():
        needle = q.strip().lower()
        movies = [m for m in movies if needle in m.title.lower()]

    genres = show_all_genres_db()
    directors = show_all_directors_db()

    return templates.TemplateResponse(
        request,
        "movies/list.html",
        {
            "title": "Películas",
            "movies": movies,
            "genres": genres,
            "genre_names": {g.id: g.name for g in genres},
            "director_names": {d.id: d.name for d in directors},
            "selected_genre_id": selected_genre_id,
            "selected_watched": watched,
            "q": q,
        },
    )


@router.get("/web/movies/new", response_class=HTMLResponse)
async def new_movie_page(request: Request):
    return templates.TemplateResponse(
        request,
        "movies/new_movie.html",
        {
            "title": "Nueva Película",
            "genres": show_all_genres_db(),
            "directors": show_active_directors_db(),
        },
    )


@router.post("/web/movies/new", response_class=HTMLResponse)
async def create_movie_from_form(
    request: Request,
    title: str = Form(...),
    director_id: int = Form(...),
    genre_id: int = Form(...),
    year: int = Form(...),
    age_rating: AgeRating = Form(AgeRating.PG_13),
    watched: bool = Form(False),
    image: Optional[UploadFile] = File(None),
):
    try:
        image_url = save_image(image, "movies") if image and image.filename else None
        movie_data = MovieBase(
            title=title.strip(),
            director_id=director_id,
            genre_id=genre_id,
            year=year,
            age_rating=age_rating,
            watched=watched,
            image_url=image_url,
        )
        create_movie_db(movie_data)
        return RedirectResponse(url="/web/movies", status_code=303)
    except (ValueError, ValidationError, HTTPException) as e:
        detail = e.detail if isinstance(e, HTTPException) else str(e)
        return templates.TemplateResponse(
            request,
            "movies/new_movie.html",
            {
                "title": "Nueva Película",
                "error": detail,
                "title_val": title,
                "genres": show_all_genres_db(),
                "directors": show_active_directors_db(),
            },
            status_code=400,
        )


@router.get("/web/movies/{movie_id}", response_class=HTMLResponse)
async def movie_detail_page(request: Request, movie_id: int, error: Optional[str] = None):
    movie = find_one_movie_db(movie_id)
    if not movie:
        raise HTTPException(status_code=404, detail=f"Movie {movie_id} not found")
    return templates.TemplateResponse(
        request,
        "movies/detail.html",
        {
            "title": movie.title,
            "movie": movie,
            "director": find_one_director_db(movie.director_id),
            "genre": find_one_genre_db(movie.genre_id),
            "error": error,
        },
    )


@router.post("/web/movies/{movie_id}/toggle-watched")
async def toggle_movie_watched(movie_id: int, request: Request):
    movie = find_one_movie_db(movie_id)
    if movie:
        update_one_movie_db(movie_id, MovieUpdate(watched=not movie.watched))
    referer = request.headers.get("referer") or "/web/movies"
    return RedirectResponse(url=referer, status_code=303)


@router.post("/web/movies/{movie_id}/poster")
async def update_movie_poster(movie_id: int, image: UploadFile = File(...)):
    try:
        image_url = save_image(image, "movies")
        if image_url:
            update_one_movie_db(movie_id, MovieUpdate(image_url=image_url))
        return RedirectResponse(url=f"/web/movies/{movie_id}", status_code=303)
    except HTTPException as e:
        return RedirectResponse(url=f"/web/movies/{movie_id}?error={quote(str(e.detail))}", status_code=303)


@router.post("/web/movies/{movie_id}/delete")
async def delete_movie_from_form(movie_id: int):
    delete_one_movie_db(movie_id)
    return RedirectResponse(url="/web/movies", status_code=303)
