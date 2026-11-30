from fastapi import APIRouter, HTTPException, UploadFile, status
from data.image_storage import save_image
from models.movie import MovieBase, Movie, MovieUpdate
from data.db.operations.movie_db import (
    create_movie_db,
    show_all_movies_db,
    find_one_movie_db,
    update_one_movie_db,
    delete_one_movie_db,
    filter_movies_by_genre_db,
)

router = APIRouter(prefix="/movies", tags=["Movies"])


@router.post("", response_model=Movie, status_code=status.HTTP_201_CREATED)
async def create_movie(movie: MovieBase):
    try:
        return create_movie_db(movie)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[Movie])
async def show_movies():
    return show_all_movies_db()


@router.get("/filter", response_model=list[Movie])
async def filter_movies_by_genre(genre_id: int):
    movies = filter_movies_by_genre_db(genre_id)
    if not movies:
        raise HTTPException(status_code=404, detail=f"No movies found for genre {genre_id}")
    return movies


@router.get("/{id}", response_model=Movie)
async def show_one_movie(id: int):
    movie = find_one_movie_db(id)
    if not movie:
        raise HTTPException(status_code=404, detail=f"Movie {id} not found")
    return movie


@router.patch("/{id}", response_model=Movie)
async def update_movie(id: int, movie: MovieUpdate):
    try:
        updated = update_one_movie_db(id, movie)
        if not updated:
            raise HTTPException(status_code=404, detail=f"Movie {id} not found")
        return updated
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{id}", response_model=Movie)
async def delete_movie(id: int):
    deleted = delete_one_movie_db(id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Movie {id} not found")
    return deleted


@router.post("/image", status_code=status.HTTP_201_CREATED)
async def upload_movie_image(image: UploadFile):
    return {"image_url": save_image(image, "movies")}
