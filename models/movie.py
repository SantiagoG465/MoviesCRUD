from typing import Optional
from sqlmodel import Field, SQLModel

from enums.age_rating import AgeRating


class MovieBase(SQLModel):
    title: str = Field(min_length=1, max_length=100)
    director_id: int = Field(foreign_key="director.id")
    year: int = Field(gt=1888, le=2026)
    watched: bool = False
    genre_id: int = Field(foreign_key="genre.id")
    age_rating: AgeRating = AgeRating.PG_13
    image_url: Optional[str] = None


class Movie(MovieBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class MovieUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=100)
    director_id: Optional[int] = None
    year: Optional[int] = Field(default=None, gt=1888, le=2026)
    watched: Optional[bool] = None
    genre_id: Optional[int] = None
    age_rating: Optional[AgeRating] = None
    image_url: Optional[str] = None
