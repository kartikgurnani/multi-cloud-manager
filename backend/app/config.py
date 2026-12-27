from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Multi Cloud Manager"
    secret_key: str = "dev-only-change-me"
    database_url: str = "sqlite:///./multicloud.db"
    access_token_expire_minutes: int = 1440
    cors_origins: str = "http://localhost:5173"
    model_config = {"env_file": ".env", "extra": "ignore"}

settings = Settings()
