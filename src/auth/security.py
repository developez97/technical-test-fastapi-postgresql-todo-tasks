from fastapi import Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional
from .schemas import TokenClaimsSchema
from ..settings import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: TokenClaimsSchema, expires_delta: Optional[timedelta] = None):
    to_encode = data.model_dump()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_mins)
    to_encode.update({"exp": expire, "user_id": str(data.user_id), "is_superuser": data.is_superuser})
    encoded_jwt = jwt.encode(to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return encoded_jwt

def decode_access_token(token: str) -> TokenClaimsSchema | None:
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        return TokenClaimsSchema(**payload)
    except jwt.DecodeError:
        return None
    

class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super(JWTBearer, self).__init__(auto_error=auto_error)

    async def __call__(self, request: Request):
        credentials: HTTPAuthorizationCredentials = await super(JWTBearer, self).__call__(request)
        if credentials:
            if not credentials.scheme == "Bearer":
                raise HTTPException(status_code=403, detail="invalid authentication scheme.")
            if not self.verify_jwt(credentials.credentials):
                raise HTTPException(status_code=403, detail="invalid token or expired token.")
            return credentials.credentials
        else:
            raise HTTPException(status_code=403, detail="invalid authorization code.")

    def verify_jwt(self, jwtoken: str) -> bool:
        isTokenValid: bool = False
        try:
            payload = decode_access_token(jwtoken)
        except:
            payload = None
        if payload:
            isTokenValid = True

        return isTokenValid

class SuperuserJWTBearer(JWTBearer):
    def __init__(self, auto_error: bool = True):
        super(SuperuserJWTBearer, self).__init__(auto_error=auto_error)

    async def __call__(self, request: Request):
        token = await super(SuperuserJWTBearer, self).__call__(request)
        payload = decode_access_token(token)
        if not payload.is_superuser:
            raise HTTPException(status_code=403, detail="unahutorized.")
        return token