from fastapi import APIRouter, Depends, HTTPException
from mysite.database.models import UserProfile, Token
from mysite.database.schema import UserProfileOutSchema, UserProfileInputSchema, UserProfileLoginSchema
from mysite.database.db import SessionLocal
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from mysite.config import SECRET_KEY, REFRESH_TOKEN_EXPIRE_DAYS, ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM
from datetime import timedelta, datetime
from typing import Optional
from jose import jwt


oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

auth_router = APIRouter(prefix='/auth', tags=['Auth'])


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_password_hash(password):
    return pwd_context.hash(password)


def verify_password(plain_password, hash_password):
    return pwd_context.verify(plain_password, hash_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta if expires_delta else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict):
    return create_access_token(data, expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))


@auth_router.post("/register/")
async def register(user:UserProfileInputSchema, db:Session=Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.username==user.username).first()
    email_db = db.query(UserProfile).filter(UserProfile.email == user.email).first()
    if user_db or email_db:
        raise HTTPException(status_code=404, detail="username or email с таким именем существует")

    hash_password = get_password_hash(user.password)
    user_data = UserProfile(
        first_name = user.first_name,
        last_name = user.last_name,
        username = user.username,
        email = user.email,
        age = user.age,
        phone_number = user.phone_number,
        user_image = user.user_image,
        password = hash_password
    )
    db.add(user_data)
    db.commit()
    db.refresh(user_data)
    return {"message": "Saved"}


@auth_router.post("/login/", response_model=dict)
async def login(user: UserProfileLoginSchema, db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.username==user.username).first()
    if not user_db or not verify_password(user.password, user_db.password):
        raise HTTPException(detail = 'Неправильные данные', status_code=401)

    access_token = create_access_token({'sub': user_db.username})
    refresh_token = create_refresh_token({'sub': user_db.username})

    token_db = Token(user_id=user_db.id, token=refresh_token)

    db.add(token_db)
    db.commit()


    return {"access_token": access_token, "refresh_token": refresh_token, "token_type": "bearer"}


@auth_router.post("/logout/")
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(Token).filter(Token.token == refresh_token).first()

    if not stored_token:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")

    db.delete(stored_token)
    db.commit()

    return {"message": "Logged"}


@auth_router.post("/refresh/")
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(Token).filter(Token.token == refresh_token).first()
    if not stored_token:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")

    access_token = create_access_token({"sub": stored_token.id})

    return {"access_token": access_token, "token_type": "bearer"}