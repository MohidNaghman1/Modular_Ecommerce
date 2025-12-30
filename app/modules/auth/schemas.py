from pydantic import BaseModel, EmailStr

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    
    class Config:
        from_attributes = True  


class TokenSchema(BaseModel):
    access_token: str
    token_type: str
    refresh_token: str

class RegisterSchema(BaseModel):
    username: str
    email: EmailStr
    password: str


