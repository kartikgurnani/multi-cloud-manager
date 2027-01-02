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
    # Optional OpenID Connect authorization-code integration.
    oidc_authorize_url: str = ""
    oidc_token_url: str = ""
    oidc_jwks_url: str = ""
    oidc_issuer: str = ""
    oidc_client_id: str = ""
    oidc_client_secret: str = ""
    oidc_redirect_uri: str = "http://localhost:8000/api/v1/auth/oauth2/callback"
    oidc_scope: str = "openid email profile"
    oidc_cookie_secure: bool = True
    github_token: str = ""
    fastly_api_token: str = ""
    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
