from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, Annotated
from uuid import UUID


class UserBase(BaseModel):
    username: str
    email: str

class UserCreateSchema(UserBase):
    password: str
    is_superuser: Optional[bool] = False

class UserUpdateSchema(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    name: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None

class UserDetailSchema(UserBase):
    id: UUID
    is_active: bool
    is_superuser: bool
    created_at: datetime
    password: Annotated[str, Field(exclude=True)]
    
    model_config = ConfigDict(from_attributes=True)
        
        
class UserListItemScema(BaseModel):
    id: UUID
    username: str
    email: str
    is_active: bool
    is_superuser: bool
    created_at: datetime
    
class UserFilterSchema(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    is_superuser: Optional[bool] = None
    created_at_gte: Optional[datetime] = None
    created_at_lte: Optional[datetime] = None