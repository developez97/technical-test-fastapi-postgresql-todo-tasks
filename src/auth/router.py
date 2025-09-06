from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from sqlalchemy.orm import Session
from .schemas import TokenSchema, LoginRequestSchema
from .service import login_user
from ..database import get_db
from .security import JWTBearer

router = APIRouter(prefix="/accounts", tags=["account"])

@router.post("/signin/", response_model=TokenSchema)
def login(
    db: Annotated[Session, Depends(get_db)],
    form_data: OAuth2PasswordRequestForm = Depends()
):
    login_data = LoginRequestSchema(username=form_data.username, password=form_data.password)
    return login_user(db, login_data)

@router.post("/signout/", dependencies=[Depends(JWTBearer())])
def logout():
    # TODO: Implement
    return {"message": "Successfully logged out"}