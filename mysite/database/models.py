from enum import Enum as PyEnum
from datetime import datetime, date
from typing import Optional, List
from decimal import Decimal

from sqlalchemy import (Integer, String, Text, DECIMAL, SmallInteger,
                        Enum, DateTime, ForeignKey, Date, Boolean)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .db import Base


class StatusChoices(str, PyEnum):
    simple = 'SimpleUser'
    owner = 'OwnerUser'


class TypeChoices(str, PyEnum):
    lux = 'люкс'
    family = 'семейный'
    single = 'одноместный'
    double = 'двухместный'


class StatusRoomChoices(str, PyEnum):
    booked = 'забронирован'
    free = 'свободен'
    busy = 'занят'


class StatusBookingChoices(str, PyEnum):
    cancelled = 'отменено'
    confirmed = 'подтверждено'


class UserProfile(Base):
    __tablename__ = 'profile'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(30))
    last_name: Mapped[str] = mapped_column(String(50))
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    user_image: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    age: Mapped[Optional[int]] = mapped_column(SmallInteger, nullable=True)
    phone_number: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    status: Mapped[StatusChoices] = mapped_column(Enum(StatusChoices), default=StatusChoices.simple)
    date_registered: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user_token: Mapped[List['Token']] = relationship(back_populates='token_user', cascade='all, delete-orphan')

    hotel_owner: Mapped[List['Hotel']] = relationship(back_populates='owner', cascade='all, delete-orphan')
    user_review: Mapped[List['Review']] = relationship(back_populates='user', cascade='all, delete-orphan')
    user_bookings: Mapped[List['Booking']] = relationship(back_populates='user_book', cascade='all, delete-orphan')

    def __str__(self):
        return f"{self.username}, {self.first_name}"


class Token(Base):
    __tablename__ = 'refresh_token'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("profile.id"))
    token_user: Mapped[UserProfile] = relationship(UserProfile, back_populates='user_token')
    token: Mapped[str] = mapped_column(String)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Hotel(Base):
    __tablename__ = 'hotel'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_image: Mapped[str] = mapped_column(String)
    hotel_name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str] = mapped_column(Text)
    hotel_stars: Mapped[int] = mapped_column(SmallInteger)
    country: Mapped[str] = mapped_column(String(50))
    city: Mapped[str] = mapped_column(String(50))
    address: Mapped[str] = mapped_column(String(50), unique=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))
    created_date: Mapped[date] = mapped_column(Date, default=date.today)

    # Отношения
    owner: Mapped['UserProfile'] = relationship(back_populates='hotel_owner')
    images: Mapped[List['HotelImage']] = relationship(back_populates='hotel', cascade='all, delete-orphan')
    rooms: Mapped[List['Room']] = relationship(back_populates='hotel_room', cascade='all, delete-orphan')
    reviews: Mapped[List['Review']] = relationship(back_populates='review_hotel', cascade='all, delete-orphan')
    hotel_bookings: Mapped[List['Booking']] = relationship(back_populates='hotel_book', cascade='all, delete-orphan')

    def __str__(self):
        return self.hotel_name


class HotelImage(Base):
    __tablename__ = 'hotel_image'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotel.id'))
    hotel_image: Mapped[str] = mapped_column(String)

    hotel: Mapped['Hotel'] = relationship(back_populates='images')

    def __str__(self):
        return f"Image for {self.hotel.hotel_name}"


class Room(Base):
    __tablename__ = 'room'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotel.id'))
    room_number: Mapped[int] = mapped_column(Integer)
    room_type: Mapped[TypeChoices] = mapped_column(Enum(TypeChoices), default=TypeChoices.single)
    room_status: Mapped[StatusRoomChoices] = mapped_column(Enum(StatusRoomChoices), default=StatusRoomChoices.free)
    price: Mapped[Decimal] = mapped_column(DECIMAL(10, 2))
    all_inclusive: Mapped[bool] = mapped_column(Boolean, default=False)
    room_description: Mapped[str] = mapped_column(Text)

    # Отношения
    hotel_room: Mapped['Hotel'] = relationship(back_populates='rooms')
    room_images: Mapped[List['RoomImage']] = relationship(back_populates='room', cascade='all, delete-orphan')
    room_bookings: Mapped[List['Booking']] = relationship(back_populates='room_book', cascade='all, delete-orphan')

    def __str__(self):
        return f'{self.room_number} - {self.room_type.value}'


class RoomImage(Base):
    __tablename__ = 'room_image'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    room_id: Mapped[int] = mapped_column(ForeignKey('room.id'))
    room_image: Mapped[str] = mapped_column(String)

    room: Mapped['Room'] = relationship(back_populates='room_images')

    def __str__(self):
        return f"Image for room {self.room.room_number}"


class Booking(Base):
    __tablename__ = 'booking'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotel.id'))
    room_id: Mapped[int] = mapped_column(ForeignKey('room.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))
    checkin_date: Mapped[datetime] = mapped_column(DateTime)
    checkout_date: Mapped[datetime] = mapped_column(DateTime)
    total_price: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[StatusBookingChoices] = mapped_column(Enum(StatusBookingChoices), default=StatusBookingChoices.confirmed)

    # Отношения
    hotel_book: Mapped['Hotel'] = relationship(back_populates='hotel_bookings')
    room_book: Mapped['Room'] = relationship(back_populates='room_bookings')
    user_book: Mapped['UserProfile'] = relationship(back_populates='user_bookings')

    def __str__(self):
        return f"Booking {self.id} by {self.user_book.username} - Status: {self.status.value}"


class Review(Base):
    __tablename__ = 'review'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hotel_id: Mapped[int] = mapped_column(ForeignKey('hotel.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('profile.id'))
    text: Mapped[str] = mapped_column(Text)
    stars: Mapped[int] = mapped_column(SmallInteger)
    create_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Отношения
    review_hotel: Mapped['Hotel'] = relationship(back_populates='reviews')
    user: Mapped['UserProfile'] = relationship(back_populates='user_review')

    def __str__(self):
        return f'{self.review_hotel.hotel_name} - {self.user.username}'