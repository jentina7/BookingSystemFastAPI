import uvicorn
from fastapi import FastAPI
from mysite.api import auth, booking, hotel_image, hotel, review, room_image, room, users
from mysite.admin.setup import setup_admin

mysite = FastAPI(title='Booking App')

mysite.include_router(users.users_router)
mysite.include_router(booking.booking_router)
mysite.include_router(hotel.hotel_router)
mysite.include_router(hotel_image.hotel_image_router)
mysite.include_router(room.room_router)
mysite.include_router(room_image.room_image_router)
mysite.include_router(review.review_router)
mysite.include_router(auth.auth_router)
setup_admin(mysite)


if __name__ =='__main__':
    uvicorn.run(mysite, host='127.0.0.1', port=8002)
