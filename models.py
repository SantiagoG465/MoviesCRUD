from typing import Optional
from pydantic import BaseModel, Field


class GenreBase(BaseModel):
    name: str = Field(min_length=3, max_length=50)


class Genre(GenreBase):
    id: Optional[int] = None


class GenreUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=50)


class DirectorBase(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    nationality: str = Field(min_length=2, max_length=60)
    is_active: bool = True


class Director(DirectorBase):
    id: Optional[int] = None


class DirectorUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=100)
    nationality: Optional[str] = Field(default=None, min_length=2, max_length=60)
    is_active: Optional[bool] = None


class MovieBase(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    director_id: int
    year: int = Field(gt=1888, le=2026)
    watched: bool = False
    genre_id: int


class Movie(MovieBase):
    id: Optional[int] = None


class MovieUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    director_id: Optional[int] = None
    year: Optional[int] = Field(default=None, gt=1888, le=2026)
    watched: Optional[bool] = None
    genre_id: Optional[int] = None
