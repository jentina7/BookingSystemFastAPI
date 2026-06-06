from mysite.database.models import (UserProfile, Hotel, HotelImage, Room, RoomImage, Booking, Review)
from sqladmin import ModelView


class UserProfileAdmin(ModelView, model=UserProfile):
    column_list = [UserProfile.id, UserProfile.username, UserProfile.email, UserProfile.status]


class HotelAdmin(ModelView, model=Hotel):
    column_list = [Hotel.id, Hotel.hotel_name, Hotel.country, Hotel.city, Hotel.hotel_stars]


class HotelImageAdmin(ModelView, model=HotelImage):
    column_list = [HotelImage.id, HotelImage.hotel_id]


class RoomAdmin(ModelView, model=Room):
    column_list = [Room.id, Room.hotel_id, Room.room_number, Room.room_type, Room.room_status, Room.price]


class RoomImageAdmin(ModelView, model=RoomImage):
    column_list = [RoomImage.id, RoomImage.room_id]


class BookingAdmin(ModelView, model=Booking):
    column_list = [Booking.id, Booking.hotel_id, Booking.room_id, Booking.user_id, Booking.status]


class ReviewAdmin(ModelView, model=Review):
    column_list = [Review.id, Review.hotel_id, Review.user_id, Review.stars]