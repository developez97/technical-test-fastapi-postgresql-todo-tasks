from pydantic import BaseModel, Field
from fastapi import Query


class LimitOffsetPaginationSchema(BaseModel):
    limit: int = Field(20, json_schema_extra={"minimum": 0, "maximum": 50})
    offset: int = Field(0, json_schema_extra={"minimum": 0})
    total: int = Field(0, json_schema_extra={"minimum": 0})


async def get_pagination(
    limit: int = Query(20, ge=0, le=50),
    offset: int = Query(0, ge=0)
) -> LimitOffsetPaginationSchema:
    return LimitOffsetPaginationSchema(limit=limit, offset=offset)