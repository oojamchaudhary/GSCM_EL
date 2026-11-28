from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "AI Supplier Selection System"
    SECRET_KEY: str = "change-me-in-production-use-a-real-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480
    DATABASE_URL: str = "sqlite:///./supplier_db.sqlite"

    class Config:
        env_file = ".env"


settings = Settings()
