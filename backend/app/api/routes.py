from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.security import create_access_token, verify_password
from app.db.base import get_db
from app.models.user import User
from app.models.car import Car
from app.schemas.auth import Token
from app.schemas.car import CarOut
from app.api.deps import get_current_user


router = APIRouter(prefix="/api")


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    access_token = create_access_token(subject=user.username)
    return Token(access_token=access_token)


@router.get("/cars", response_model=list[CarOut])
def list_cars(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    cars = db.query(Car).order_by(Car.id.desc()).all()
    return cars

