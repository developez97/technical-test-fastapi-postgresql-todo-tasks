from pydantic import BaseModel
from typing import Generic, TypeVar
from .pagination import LimitOffsetPaginationSchema

T = TypeVar('T')

class ResponseLimitOffsetPaginationSchema(BaseModel, Generic[T]):
    data: T
    pagination: LimitOffsetPaginationSchema | None
