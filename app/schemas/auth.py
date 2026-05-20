from pydantic import EmailStr, Field

from app.schemas.base import APIModel


class UserRegister(APIModel):
    full_name: str = Field(min_length=3, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(APIModel):
    email: EmailStr
    password: str


class Token(APIModel):
    access_token: str
    token_type: str = "bearer"
