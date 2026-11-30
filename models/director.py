from typing import Optional
from pydantic import BaseModel, Field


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
