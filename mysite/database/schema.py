from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal
from .models import StatusChoices, TypeChoices, StatusRoomChoices, StatusBookingChoices


class UserProfileOutSchema(BaseModel):
    id: int
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    user_image: Optional[str]
    age: Optional[int]
    phone_number: Optional[str]
    status: StatusChoices
    date_registered: datetime

    class Config:
        from_attributes = True


class UserProfileInputSchema(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    password: str
    user_image: Optional[str] = None
    age: Optional[int] = None
    phone_number: Optional[str] = None


class UserProfileLoginSchema(BaseModel):
    username: str
    password: str


class HotelImageOutSchema(BaseModel):
    id: int
    hotel_id: int
    hotel_image: str

    class Config:
        from_attributes = True


class HotelImageInputSchema(BaseModel):
    hotel_id: int
    hotel_image: str


class HotelOutSchema(BaseModel):
    id: int
    owner_id: int
    hotel_image: str
    hotel_name: str
    description: str
    hotel_stars: int
    country: str
    city: str
    address: str
    created_date: date
    # при выводе отеля сразу выводились его картинки:
    images: List[HotelImageOutSchema] = []

    class Config:
        from_attributes = True


class HotelInputSchema(BaseModel):
    owner_id: int
    hotel_image: str
    hotel_name: str
    description: str
    hotel_stars: int = Field(..., ge=1, le=5)
    country: str
    city: str
    address: str


class RoomImageOutSchema(BaseModel):
    id: int
    room_id: int
    room_image: str

    class Config:
        from_attributes = True


class RoomImageInputSchema(BaseModel):
    room_id: int
    room_image: str


class RoomOutSchema(BaseModel):
    id: int
    hotel_id: int
    room_number: int
    room_type: TypeChoices
    room_status: StatusRoomChoices
    price: Decimal
    all_inclusive: bool
    room_description: str
    room_images: List[RoomImageOutSchema] = []

    class Config:
        from_attributes = True


class RoomInputSchema(BaseModel):
    hotel_id: int
    room_number: int
    room_type: TypeChoices = TypeChoices.single
    room_status: StatusRoomChoices = StatusRoomChoices.free
    price: Decimal
    all_inclusive: bool = False
    room_description: str


class BookingOutSchema(BaseModel):
    id: int
    hotel_id: int
    room_id: int
    user_id: int
    checkin_date: datetime
    checkout_date: datetime
    total_price: int
    status: StatusBookingChoices

    class Config:
        from_attributes = True


class BookingInputSchema(BaseModel):
    hotel_id: int
    room_id: int
    checkin_date: datetime
    checkout_date: datetime


class ReviewOutSchema(BaseModel):
    id: int
    hotel_id: int
    user_id: int
    text: str
    stars: int
    create_date: datetime

    class Config:
        from_attributes = True


class ReviewInputSchema(BaseModel):
    user_id: int
    hotel_id: int
    text: str
    stars: int = Field(..., ge=1, le=5)