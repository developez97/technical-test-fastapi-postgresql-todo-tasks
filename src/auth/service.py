from sqlalchemy.orm import Session
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from datetime import timedelta
from ..users.models import User
from .security import verify_password, create_access_token, decode_access_token
from .schemas import LoginRequestSchema, TokenSchema, TokenClaimsSchema
from ..database import get_db
from ..settings import settings


oauth_sheme = OAuth2PasswordBearer(tokenUrl='accounts/signin/')

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if not user or not verify_password(password, user.password):
        return None
    return user

def login_user(db: Session, login_data: LoginRequestSchema) -> TokenSchema:
    user = authenticate_user(db, login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="inactive user"
        )
    
    access_token_expires = timedelta(minutes=settings.jwt_expire_mins)
    access_token = create_access_token(
        data=TokenClaimsSchema(username=user.username, user_id=user.id, is_superuser=user.is_superuser),
        expires_delta=access_token_expires
    )
    
    return TokenSchema(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        username=user.username,
        is_superuser=user.is_superuser,
    )
    

def get_current_user(token: Annotated[str, Depends(oauth_sheme)], db: Annotated[Session, Depends(get_db)]) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if not payload:
        raise credentials_exception
    
    username: str = payload.username
    if username is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == username).first()
    if user is None or not user.is_active:
        raise credentials_exception
    
    return user

def get_authenticated_user(authenticated_user: User = Depends(get_current_user)) -> User:
    if not authenticated_user.is_active:
        raise HTTPException(status_code=400, detail="inactive user")
    return authenticated_user