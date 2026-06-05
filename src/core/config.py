from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    ENVIRONMENT: str = "development"
    SECRET_KEY: str
    API_KEY: str = "dev-api-key"

    class Config:
        env_file = ".env"


settings = Settings()
