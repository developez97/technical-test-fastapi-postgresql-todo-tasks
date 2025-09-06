from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status
from uuid import UUID
from .models import User
from .schemas import UserCreateSchema, UserUpdateSchema, UserFilterSchema
from ..auth.security import get_password_hash
from ..pagination import LimitOffsetPaginationSchema

def apply_pagination(query, pagination: LimitOffsetPaginationSchema):
    if pagination.limit and pagination.limit > 0:
        query = query.limit(pagination.limit)
    if pagination.offset:
        query = query.offset(pagination.offset)
    return query

def apply_filters(query, filters: UserFilterSchema):
    if filters.username:
        query = query.filter(User.username.ilike(f"%{filters.username}%"))
    if filters.email:
        query = query.filter(User.email.ilike(f"%{filters.email}%"))
    if filters.is_superuser is not None:
        query = query.filter(User.is_superuser == filters.is_superuser)
    if filters.created_at_lte:
        query = query.filter(User.created_at <= filters.created_at_lte)
    if filters.created_at_gte:
        query = query.filter(User.created_at >= filters.created_at_gte)
    return query

def get_user(db: Session, user_id: UUID):
    return db.query(User).filter(User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()

def get_base_query(db: Session, filters: UserFilterSchema | None = None):
    query = db.query(User)
    if filters:
        query = apply_filters(query, filters)
    return query

def get_total_count(query) -> int:
    return query.count()

async def get_users(db: Session, pagination: LimitOffsetPaginationSchema | None = None, filters: UserFilterSchema | None = None) -> list[User]:
    query = db.query(User)
    if filters:
        query = apply_filters(query, filters)
    if pagination:
        query = apply_pagination(query, pagination)
    return query.all()

def create_user(db: Session, user: UserCreateSchema):
    db_user = get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="username already registered"
        )
    
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        password=hashed_password,
        is_superuser=user.is_superuser if hasattr(user, 'is_superuser') else False,
    )
    
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="error creating user"
        )

def update_user(db: Session, user_id: UUID, user: UserUpdateSchema):
    db_user = get_user(db, user_id=user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found"
        )
    
    update_data = user.model_dump(exclude_unset=True)
    
    if "username" in update_data:
        existing_user = get_user_by_username(db, username=update_data["username"])
        if existing_user and existing_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="username already registered"
            )
    
    if "password" in update_data:
        hashed_password = get_password_hash(update_data["password"])
        update_data["hashed_password"] = hashed_password
        del update_data["password"]
    
    for field in update_data:
        setattr(db_user, field, update_data[field])
    
    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="error updating user"
        )

def delete_user(db: Session, user_id: UUID):
    db_user = get_user(db, user_id=user_id)
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found"
        )
    
    db.delete(db_user)
    db.commit()
    return {"message": "user deleted successfully"}