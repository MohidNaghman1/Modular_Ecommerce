from pydantic import BaseModel
from typing import List, Optional



# --- Schemas ---
class OrderItemIn(BaseModel):
    product_id: int
    quantity: int

class OrderOut(BaseModel):
    id: int
    user_id: int
    total: int
    status: str
    created_at: str
    class Config:
        orm_mode = True

class OrderItemOut(BaseModel):
    id: int
    order_id: int
    product_id: int
    quantity: int
    price: int
    class Config:
        orm_mode = True

class OrderStatusUpdate(BaseModel):
    status: str
