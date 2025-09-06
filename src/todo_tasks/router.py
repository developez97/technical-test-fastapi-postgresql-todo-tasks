from fastapi import APIRouter, Query, Depends, Body, HTTPException
from typing import Annotated, List
from sqlalchemy.orm import Session
from . import schemas
from . import service
from ..responses import ResponseLimitOffsetPaginationSchema
from ..pagination import LimitOffsetPaginationSchema, get_pagination
from ..database import get_db
from ..auth.security import JWTBearer
from ..auth.service import get_current_user
from ..users.models import User
from uuid import UUID


router = APIRouter(prefix="/tasks", tags=['tasks'], dependencies=[Depends(JWTBearer())])

@router.get(path="", response_model=ResponseLimitOffsetPaginationSchema[List[schemas.TodoTaskListItemSchema]])
async def get_todo_tasks_list(
        db: Annotated[Session, Depends(get_db)],
        current_user: Annotated[User, Depends(get_current_user)],
        pagination: Annotated[LimitOffsetPaginationSchema, Depends(get_pagination)],
        filters: Annotated[schemas.TodoTaskFilterSchema, Query()]=None,
    ):
    base_query = service.get_base_query(db, current_user.id, filters)
    data = await service.get_todo_tasks_list(db, current_user.id, pagination, filters)
    pagination.total = service.get_total_count(base_query) 
    
    return ResponseLimitOffsetPaginationSchema[List[schemas.TodoTaskListItemSchema]](
        data=[schemas.TodoTaskListItemSchema.model_validate(d, from_attributes=True) for d in data],
        pagination=pagination
    )

@router.get(path="/{id}", response_model=schemas.TodoTaskDetailSchema)
async def retriview_todo_task(
    db: Annotated[Session, Depends(get_db)],
    id: UUID,
    current_user: Annotated[User, Depends(get_current_user)]
):
    task = await service.get_todo_task(db, id, current_user.id)
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    return schemas.TodoTaskDetailSchema.model_validate(task, from_attributes=True)

@router.post(path="", response_model=schemas.TodoTaskDetailSchema)
async def create_todo_task(
    db: Annotated[Session, Depends(get_db)],
    data: Annotated[schemas.TodoTaskCreateShema, Body()],
    current_user: Annotated[User, Depends(get_current_user)]
):
    new_task = service.create_todo_task(db, current_user.id, data)
    return schemas.TodoTaskDetailSchema.model_validate(new_task, from_attributes=True)

@router.put(path="/{id}", response_model=schemas.TodoTaskDetailSchema)
async def update_todo_task(
    db: Annotated[Session, Depends(get_db)],
    id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
    data: Annotated[schemas.TodoTaskUpdateSchema, Body()]
):
    updated_task = await service.update_todo_task(db, id, current_user.id, data)
    return schemas.TodoTaskDetailSchema.model_validate(updated_task, from_attributes=True)

@router.delete(path="/{id}")
async def delete_todo_task(
    db: Annotated[Session, Depends(get_db)],
    id: UUID,
    current_user: Annotated[User, Depends(get_current_user)]
) -> dict:
    await service.delete_todo_task(db, id, current_user.id)
    return {}