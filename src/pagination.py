from pydantic import BaseModel, Field
from fastapi import Query


class LimitOffsetPaginationSchema(BaseModel):
    limit: int = Field(20, ge=0, le=50)
    offset: int = Field(0, ge=0)
    total: int = Field(0, gte=0) 


async def get_pagination(
    limit: int = Query(20, ge=0, le=50),
    offset: int = Query(0, ge=0)
) -> LimitOffsetPaginationSchema:
    return LimitOffsetPaginationSchema(limit=limit, offset=offset)