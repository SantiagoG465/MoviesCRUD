from fastapi import APIRouter, HTTPException, status
from models.genre import GenreBase, Genre, GenreUpdate
from data.db.operations.genre_db import (
    create_genre_db,
    show_all_genres_db,
    find_one_genre_db,
    update_one_genre_db,
    delete_one_genre_db,
)

router = APIRouter(prefix="/genres", tags=["Genres"])


@router.post("", response_model=Genre, status_code=status.HTTP_201_CREATED)
async def create_genre(genre: GenreBase):
    try:
        return create_genre_db(genre)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[Genre])
async def show_genres():
    return show_all_genres_db()


@router.get("/{id}", response_model=Genre)
async def show_one_genre(id: int):
    genre = find_one_genre_db(id)
    if not genre:
        raise HTTPException(status_code=404, detail=f"Genre {id} not found")
    return genre


@router.patch("/{id}", response_model=Genre)
async def update_genre(id: int, genre: GenreUpdate):
    try:
        updated = update_one_genre_db(id, genre)
        if not updated:
            raise HTTPException(status_code=404, detail=f"Genre {id} not found")
        return updated
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{id}", response_model=Genre)
async def delete_genre(id: int):
    try:
        deleted = delete_one_genre_db(id)
        if not deleted:
            raise HTTPException(status_code=404, detail=f"Genre {id} not found")
        return deleted
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
