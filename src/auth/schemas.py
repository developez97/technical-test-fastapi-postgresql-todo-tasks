from pydantic import BaseModel
from uuid import UUID

class TokenSchema(BaseModel):
    access_token: str
    token_type: str
    user_id: UUID
    username: str
    is_superuser: bool = False
    
class LoginRequestSchema(BaseModel):
    username: str
    password: str

class TokenClaimsSchema(BaseModel):
    username: str
    user_id: UUID
    is_superuser: bool