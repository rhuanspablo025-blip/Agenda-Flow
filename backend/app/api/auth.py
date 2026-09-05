from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.dependencies import DatabaseSession
from app.models import Shop, User
from app.schemas import LoginInput, RegisterInput, TokenOutput
from app.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenOutput, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterInput, db: DatabaseSession) -> TokenOutput:
    shop = Shop(name=data.shop_name, slug=data.shop_slug)
    user = User(name=data.name, email=str(data.email).lower(), password_hash=hash_password(data.password), shop=shop)
    db.add(user)
    try:
        await db.commit()
    except IntegrityError as error:
        await db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="E-mail ou slug ja esta em uso.") from error
    return TokenOutput(access_token=create_access_token(str(user.id), str(shop.id)))


@router.post("/login", response_model=TokenOutput)
async def login(data: LoginInput, db: DatabaseSession) -> TokenOutput:
    user = await db.scalar(select(User).where(User.email == str(data.email).lower(), User.is_active.is_(True)))
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="E-mail ou senha invalidos.")
    return TokenOutput(access_token=create_access_token(str(user.id), str(user.shop_id)))