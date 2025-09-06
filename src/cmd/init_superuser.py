from src.users.models import User
from ..users.service import create_user
from ..users.schemas import UserCreateSchema
from ..database import get_db
from ..settings import settings

def init_superuser():
    db = next(get_db())
    existing_user = db.query(User).filter(User.username == settings.admin_username).first()
    if not existing_user:
        user_data = UserCreateSchema(
            username=settings.admin_username,
            email=settings.admin_email,
            password=settings.admin_password,
            is_superuser=True
        )
        create_user(db, user_data)
        
