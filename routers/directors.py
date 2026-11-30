from fastapi import APIRouter, HTTPException, UploadFile, status
from data.image_storage import save_image
from models.director import DirectorBase, Director, DirectorUpdate
from data.db.operations.director_db import (
    create_director_db,
    show_all_directors_db,
    show_active_directors_db,
    show_inactive_directors_db,
    find_one_director_db,
    find_director_by_name_db,
    update_one_director_db,
    deactivate_director_db,
)

router = APIRouter(prefix="/directors", tags=["Directors"])


@router.post("", response_model=Director, status_code=status.HTTP_201_CREATED)
async def create_director(director: DirectorBase):
    try:
        return create_director_db(director)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[Director])
async def show_directors():
    return show_all_directors_db()


@router.get("/active", response_model=list[Director])
async def show_active_directors():
    return show_active_directors_db()


@router.get("/inactive", response_model=list[Director])
async def show_inactive_directors():
    return show_inactive_directors_db()


@router.get("/search", response_model=Director)
async def search_director_by_name(name: str):
    director = find_director_by_name_db(name)
    if not director:
        raise HTTPException(status_code=404, detail=f"Director with name '{name}' not found")
    return director


@router.get("/{id}", response_model=Director)
async def show_one_director(id: int):
    director = find_one_director_db(id)
    if not director:
        raise HTTPException(status_code=404, detail=f"Director {id} not found")
    return director


@router.patch("/{id}", response_model=Director)
async def update_director(id: int, director: DirectorUpdate):
    try:
        updated = update_one_director_db(id, director)
        if not updated:
            raise HTTPException(status_code=404, detail=f"Director {id} not found")
        return updated
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{id}", response_model=Director)
async def deactivate_director(id: int):
    deactivated = deactivate_director_db(id)
    if not deactivated:
        raise HTTPException(status_code=404, detail=f"Director {id} not found")
    return deactivated


@router.post("/image", status_code=status.HTTP_201_CREATED)
async def upload_director_image(image: UploadFile):
    return {"image_url": save_image(image, "directors")}
