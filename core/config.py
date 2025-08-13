from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # 기본 설정
    PROJECT_NAME: str = "Tenant Management Service"
    VERSION: str = "0.1.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False

    # 서버 설정
    HOST: str = "0.0.0.0"
    PORT: int = 31020
    RELOAD: bool = True

    # Database 설정
    ADMIN_DB_HOST: str = "222.99.52.67"
    ADMIN_DB_PORT: int = 31033
    ADMIN_DB_NAME: str = "tenant_management"
    ADMIN_DB_USER: str = "admindb33"
    ADMIN_DB_PASSWORD: str = "okaydb33"
    POSTGRES_SCHEMA: str = "public"
    DB_SECRET_KEY: str = "secret"


    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()