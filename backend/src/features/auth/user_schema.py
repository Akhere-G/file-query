import re

from pydantic import BaseModel as Base
from pydantic import EmailStr, Field, field_validator

from src.schemas import BaseModel


class UserBase(BaseModel):
    username: str
    email: EmailStr = Field(description="Email is required.")

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.strip().lower()


class User(UserBase):
    id: int


class UserCreate(UserBase):
    password: str = Field(
        min_length=8,
        max_length=128,
        description="Must be between 8 and 128 characters.",
    )

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if not re.search(r"\d", value):
            raise ValueError("Must contain at least one digit.")
        if not re.search(r"[a-z]", value):
            raise ValueError("Must contain at least one lowercase character.")
        if not re.search(r"[A-Z]", value):
            raise ValueError("Must contain at least one uppercase character.")
        return value


class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, value: str) -> str:
        return value.strip().lower()


class Token(Base):
    access_token: str
    token_type: str
