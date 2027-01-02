from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Multi Cloud Manager"
    secret_key: str = "dev-only-change-me"
    database_url: str = "sqlite:///./multicloud.db"
    access_token_expire_minutes: int = 1440
    cors_origins: str = "http://localhost:5173"
    rate_limit_requests: int = 120
    rate_limit_window_seconds: int = 60
    rate_limit_redis_url: str = ""
    github_token: str = ""
    fastly_api_token: str = ""
    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
