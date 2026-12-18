from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class Movie(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    name: str = Field(min_length=1)
    description: Optional[str] = None
    duration_min: int = Field(gt=0)
    genre: str = Field(min_length=1)
    movie_id: Optional[int] = None


class User(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=120)
    password: str = Field(min_length=6)
    role: str = "user"
    user_id: Optional[int] = None


class UserRead(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    user_id: int
    username: str
    email: str
    role: str


class Hall(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, validate_assignment=True)
    name: str = Field(min_length=1, max_length=50)
    rows_count: int = Field(gt=0)
    seats_per_row: int = Field(gt=0)
    hall_id: Optional[int] = None


class SessionSchema(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    movie_id: int = Field(gt=0)
    hall_id: int = Field(gt=0)
    price: float = Field(ge=0)
    session_id: Optional[int] = None


class Booking(BaseModel):
    model_config = ConfigDict(validate_assignment=True)
    user_id: int = Field(gt=0)
    session_id: int = Field(gt=0)
    seat_row: int = Field(gt=0)
    seat_number: int = Field(gt=0)
    booking_id: Optional[int] = None