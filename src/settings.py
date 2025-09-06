from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv
from pathlib import Path


load_dotenv()

BASE_PATH = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_db: str = "postgres"
    database_url: str = "postgresql://postgres:postgres@localhost:5433/postgres"
    jwt_secret_key: str = "jwt-secret-key"
    jwt_algorithm: str = 'HS256'
    jwt_expire_mins: int = 30
    
    admin_username: str = "admin"
    admin_email: str = "admin@admin.com"
    admin_password: str = "admin"
    
    access_log_path: str = "access.log"
    

settings = Settings()