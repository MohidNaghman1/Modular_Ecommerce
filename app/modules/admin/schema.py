from pydantic import BaseModel



class UserOut(BaseModel):
    id: int
    username: str
    email: str
    class Config:
        orm_mode = True

class UserUpdate(BaseModel):
    username: str = None
    email: str = None

class AnalyticsOut(BaseModel):
    user_count: int
    order_count: int
    product_count: int
    total_sales: int


class UserRoleUpdate(BaseModel):
    role: str