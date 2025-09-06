from fastapi import HTTPException
from .models import TodoTask
from .schemas import TodoTaskCreateShema, TodoTaskUpdateSchema, TodoTaskFilterSchema
from ..pagination import LimitOffsetPaginationSchema
from sqlalchemy.orm import Session
from uuid import UUID

def apply_filters(query, filters: TodoTaskFilterSchema):
    if filters.state:
        query = query.filter(TodoTask.state == filters.state)
    if filters.title:
        query = query.filter(TodoTask.title.ilike(f"%{filters.title}%"))
    if filters.created_date_lte:
        query = query.filter(TodoTask.created_date <= filters.created_date_lte)
    if filters.created_date_gte:
        query = query.filter(TodoTask.created_date >= filters.created_date_gte)
    return query

def apply_pagination(query, pagination: LimitOffsetPaginationSchema):
    if pagination.limit and pagination.limit > 0:
        query = query.limit(pagination.limit)
    if pagination.offset:
        query = query.offset(pagination.offset)
    return query

def get_base_query(db: Session, user_id: UUID, filters: TodoTaskFilterSchema | None = None):
    query = db.query(TodoTask).filter(TodoTask.user_id == user_id)
    if filters:
        query = apply_filters(query, filters)
    return query

def get_total_count(query) -> int:
    return query.count()

async def get_todo_tasks_list(db: Session, user_id: UUID, pagination: LimitOffsetPaginationSchema | None = None, filters: TodoTaskFilterSchema | None = None) -> list[TodoTask]:
    query = db.query(TodoTask).filter(TodoTask.user_id == user_id)
    if filters:
        query = apply_filters(query, filters)
    if pagination:
        query = apply_pagination(query, pagination)

    return query.all()


async def get_todo_task(db: Session, task_id: UUID, user_id: UUID) -> TodoTask | None:
    return db.query(TodoTask).filter(TodoTask.id == task_id, TodoTask.user_id == user_id).first()


def create_todo_task(db: Session, user_id: UUID, data: TodoTaskCreateShema) -> TodoTask:
    new_task = TodoTask(
        title=data.title,
        description=data.description,
        user_id=user_id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

async def update_todo_task(db: Session, task_id: UUID, user_id: UUID, data: TodoTaskUpdateSchema) -> TodoTask:
    task = await get_todo_task(db, task_id, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(task, key, value)
    
    db.commit()
    db.refresh(task)
    return task

async def delete_todo_task(db: Session, task_id: UUID, user_id: UUID) -> None:
    task = await get_todo_task(db, task_id, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    db.delete(task)
    db.commit()