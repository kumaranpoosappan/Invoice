"""
Authentication models
"""

from pydantic import BaseModel, EmailStr
from typing import Optional


class Token(BaseModel):
    """Token response model"""
    access_token: str
    token_type: str
    user: Optional[dict] = None


class TokenData(BaseModel):
    """Token payload data"""
    username: Optional[str] = None
    email: Optional[str] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request model for JSON login"""
    username: str
    password: str


class UserCreate(BaseModel):
    """User creation model"""
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None
    role: str = "user"


class UserResponse(BaseModel):
    """User response model"""
    username: str
    email: str
    role: str
    full_name: Optional[str] = None


class UserInDB(UserResponse):
    """User model with hashed password"""
    hashed_password: str
