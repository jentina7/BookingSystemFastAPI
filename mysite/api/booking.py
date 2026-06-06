from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from mysite.database.db import SessionLocal
from mysite.database.models import Booking
from mysite.database.schema import (BookingOutSchema, BookingInputSchema)

booking_router = APIRouter(prefix='/booking', tags=['Booking'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@booking_router.post('/', response_model=BookingOutSchema)
async def create_booking(booking: BookingInputSchema, db: Session = Depends(get_db)):
    booking_db = Booking(**booking.dict())
    db.add(booking_db)
    db.commit()
    db.refresh(booking_db)
    return booking_db


@booking_router.get('/', response_model=List[BookingOutSchema])
async def list_booking(db: Session = Depends(get_db)):
    return db.query(Booking).all()


@booking_router.get('/{booking_id}/', response_model=BookingOutSchema)
async def detail_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(detail='Такого бронирования нет', status_code=400)
    return booking


@booking_router.put('/{booking_id}/', response_model=dict)
async def update_booking(booking_id: int, booking: BookingInputSchema,
                        db: Session = Depends(get_db)):
    booking_db = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking_db:
        raise HTTPException(detail='Такого бронирования нет', status_code=400)

    for booking_key, booking_value in booking.dict().items():
        setattr(booking_db, booking_key, booking_value)

    db.commit()
    db.refresh(booking_db)
    return {'message': 'Успешно изменено'}


@booking_router.delete('/{booking_id}/', response_model=dict)
async def delete_booking(booking_id: int, db: Session = Depends(get_db)):
    booking_db = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking_db:
        raise HTTPException(detail='Такого бронирования нет', status_code=400)

    db.delete(booking_db)
    db.commit()

    return {'message': 'Успешно удалено'}