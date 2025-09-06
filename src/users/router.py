from fastapi import APIRouter, Query, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List, Annotated
from ..responses import ResponseLimitOffsetPaginationSchema
from ..pagination import LimitOffsetPaginationSchema, get_pagination
from ..auth.security import JWTBearer, SuperuserJWTBearer
from ..database import get_db
from . import service
from . import schemas

router = APIRouter(prefix="/users", tags=["users"], dependencies=[Depends(SuperuserJWTBearer())])

@router.get(path="", response_model=ResponseLimitOffsetPaginationSchema[List[schemas.UserListItemScema]])
async def get_user_list(
    db: Annotated[Session, Depends(get_db)], 
    pagination: Annotated[LimitOffsetPaginationSchema, Depends(get_pagination)],
    filters: Annotated[schemas.UserFilterSchema, Query()]=None,
):
    base_query = service.get_base_query(db, filters)
    data = await service.get_users(db, pagination, filters)
    pagination.total = service.get_total_count(base_query)
    return ResponseLimitOffsetPaginationSchema[List[schemas.UserListItemScema]](
        data=[schemas.UserListItemScema.model_validate(d, from_attributes=True) for d in data],
        pagination=pagination
    )

@router.get(path="/{id}", response_model=schemas.UserDetailSchema)
async def retriview_user(db: Annotated[Session, Depends(get_db)], id: UUID):
    user = service.get_user(db, id)
    if not user:
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="user not found")
    return schemas.UserDetailSchema.model_validate(user, from_attributes=True)

@router.post(path="", response_model=schemas.UserDetailSchema)
async def create_user(db: Annotated[Session, Depends(get_db)], data: schemas.UserCreateSchema):
    user = service.create_user(db, data)
    return schemas.UserDetailSchema.model_validate(user, from_attributes=True)

@router.put(path="/{id}", response_model=schemas.UserDetailSchema)
async def update_user(db: Annotated[Session, Depends(get_db)], id: UUID, data: schemas.UserUpdateSchema):
    user = service.update_user(db, id, data)
    return schemas.UserDetailSchema.model_validate(user, from_attributes=True)

@router.delete(path="/{id}")
async def delete_user(db: Annotated[Session, Depends(get_db)], id: UUID) -> dict:
    res = service.delete_user(db, id)
    return res