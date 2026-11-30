from typing import Optional
from pydantic import BaseModel, Field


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
