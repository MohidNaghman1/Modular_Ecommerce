from pydantic import BaseModel
from typing import List, Optional


class ProductOut(BaseModel):
    id: int
    name: str
    price: int
    stock: int
    average_rating: float
    class Config:
        orm_mode = True

class ProductCreate(BaseModel):
    name: str
    price: int
    stock: int = 0
    category_ids: List[int]

class ProductUpdate(BaseModel):
    name: Optional[str]
    price: Optional[int]
    stock: Optional[int]
    category_ids: Optional[List[int]]

class CategoryOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    class Config:
        orm_mode = True

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str]

class CategoryUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]

class ReviewOut(BaseModel):
    id: int
    product_id: int
    user_id: int
    rating: int
    comment: Optional[str]
    class Config:
        orm_mode = True

class ReviewCreate(BaseModel):
    rating: int
    comment: Optional[str]

class ReviewUpdate(BaseModel):
    rating: Optional[int]
    comment: Optional[str]
