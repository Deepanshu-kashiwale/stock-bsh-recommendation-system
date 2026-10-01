from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from jose import jwt

from app.database import settings


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/login")
def admin_login(request: LoginRequest):

    if (
        request.username != settings.admin_username
        or request.password != settings.admin_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token_data = {
        "sub": settings.admin_username,
        "role": "admin",
        "exp": expire
    }

    access_token = jwt.encode(
        token_data,
        settings.jwt_secret_key,
        algorithm=ALGORITHM
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": "admin"
    }