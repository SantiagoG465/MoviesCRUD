from typing import Optional
from sqlmodel import Field, SQLModel


class GenreBase(SQLModel):
    name: str = Field(min_length=3, max_length=50)


class Genre(GenreBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class GenreUpdate(SQLModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=50)
