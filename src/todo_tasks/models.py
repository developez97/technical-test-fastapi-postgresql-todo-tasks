from ..database import Base
from sqlalchemy import Column, String, Uuid, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum
from uuid import uuid4

class State(str, Enum):
    PENDING = 'pending'
    COMPLETED = 'completed'
    

class TodoTask(Base):
    __tablename__ = 'todo_tasks'
    
    id = Column(Uuid, default=uuid4, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    state = Column(SQLEnum(State), default=State.PENDING)
    created_date = Column(DateTime, nullable=False, default=datetime.now)
    user_id = Column(Uuid, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    