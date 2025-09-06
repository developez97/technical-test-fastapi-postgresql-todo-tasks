from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Optional
from .models import State

class TodoTaskDetailSchema(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    state: State
    created_date: datetime
    user_id: UUID

class TodoTaskListItemSchema(BaseModel):
    id: UUID
    title: str
    state: State
    created_date: datetime
    
class TodoTaskCreateShema(BaseModel):
    title: str
    description: Optional[str] = None
    
class TodoTaskUpdateSchema(TodoTaskCreateShema):
    title: Optional[str] = None
    state: Optional[State] = None

class TodoTaskFilterSchema(BaseModel):
    state: Optional[State] = None
    title: Optional[str] = None
    created_date_lte: Optional[datetime] = None
    created_date_gte: Optional[datetime] = None