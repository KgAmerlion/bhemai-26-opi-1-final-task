from typing import Optional
from pydantic import BaseModel


class ItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class ItemOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    completed: bool