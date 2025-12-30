from pydantic import BaseModel
from typing import Optional


class UserProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: Optional[str]
    address: Optional[str]
    phone_number: Optional[str]
    profile_picture_url: Optional[str]

    class Config:
        orm_mode = True

class UserProfileUpdate(BaseModel):
    full_name: Optional[str]
    address: Optional[str]
    phone_number: Optional[str]
    profile_picture_url: Optional[str]

