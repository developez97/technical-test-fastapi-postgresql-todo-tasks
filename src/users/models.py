from ..database import Base
from sqlalchemy import Column, Uuid, String, Boolean, DateTime
from uuid import uuid4
from datetime import datetime

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Uuid, default=uuid4, primary_key=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)