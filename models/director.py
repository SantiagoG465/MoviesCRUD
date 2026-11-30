from typing import Optional
from sqlmodel import Field, SQLModel


class DirectorBase(SQLModel):
    name: str = Field(min_length=3, max_length=100)
    nationality: str = Field(min_length=2, max_length=60)
    is_active: bool = True
    image_url: Optional[str] = None


class Director(DirectorBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class DirectorUpdate(SQLModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=100)
    nationality: Optional[str] = Field(default=None, min_length=2, max_length=60)
    is_active: Optional[bool] = None
    image_url: Optional[str] = None
