from typing import Optional
from pydantic import BaseModel, Field


class GenreBase(BaseModel):
    name: str = Field(min_length=3, max_length=50)


class Genre(GenreBase):
    id: Optional[int] = None


class GenreUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=50)
