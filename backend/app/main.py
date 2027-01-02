from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from .config import settings
from .database import Base, engine
from .api import auth, tenants, cloud_accounts, compute, storage, networking, saml, jobs, edge, oauth, cost_optimization
from .api import auth, tenants, cloud_accounts, compute, storage, networking, saml, jobs, edge, github, cdn
from .rate_limit import RateLimitMiddleware
from .security_headers import SecurityHeadersMiddleware

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Multi-tenant multi-cloud manager — AWS, Azure, GCP, OCI, DigitalOcean & Cloudflare. "
        "The supported API contract is /api/v1. Unversioned /api routes "
        "remain available temporarily for backwards compatibility."
    ),
    openapi_url="/openapi.json",
    docs_url="/docs",
)

app.add_middleware(RateLimitMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

routers = (
    auth.router,
    tenants.router,
    cloud_accounts.router,
    compute.router,
    storage.router,
    networking.router,
    saml.router,
    jobs.router,
    edge.router,
    oauth.router,
    cost_optimization.router,
    github.router,
    cdn.router,
)

for router in routers:
    app.include_router(router, prefix="/api", include_in_schema=False)
    app.include_router(router, prefix="/api/v1", include_in_schema=True)


@app.get("/health", tags=["health"])
def health():
    return {
        "status": "ok",
        "api_versions": ["v1"],
        "segments": ["compute-engine", "storage", "networking", "jobs"],
        "providers": ["aws", "azure", "gcp", "oci", "digitalocean", "hetzner", "cloudflare"],
        "auth": ["password", "saml"],
        "segments": ["compute-engine", "storage", "networking", "jobs", "github-control-plane", "cdn-manager"],
        "providers": ["aws", "azure", "gcp", "oci", "digitalocean", "cloudflare"],
        "auth": ["local", "saml", "oidc"],
    }


@app.get("/health/live", tags=["health"])
def liveness():
    """Indicate that the API process is running; no dependency checks."""
    return {"status": "alive"}


@app.get("/health/ready", tags=["health"])
def readiness():
    """Return 200 only when the application can reach its database."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "checks": {"database": "unavailable"}},
        )
    return {"status": "ready", "checks": {"database": "ok"}}
