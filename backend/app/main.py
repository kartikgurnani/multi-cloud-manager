from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import Base, engine
from .api import auth, tenants, cloud_accounts, compute, storage, networking, saml, jobs
from .rate_limit import RateLimitMiddleware
from .api import auth, tenants, cloud_accounts, compute, storage, networking, saml

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description=(
        "Multi-tenant multi-cloud manager — AWS, Azure & GCP. "
        "The supported API contract is /api/v1. Unversioned /api routes "
        "remain available temporarily for backwards compatibility."
    ),
    openapi_url="/openapi.json",
    docs_url="/docs",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

routers = (auth.router, tenants.router, cloud_accounts.router, compute.router,
           storage.router, networking.router, saml.router)
for router in routers:
    # Keep the old paths working, but expose only the versioned contract in OpenAPI.
    app.include_router(router, prefix="/api", include_in_schema=False)
    app.include_router(router, prefix="/api/v1", include_in_schema=True)
app = FastAPI(title=settings.app_name, version="0.4.0",
              description="Multi-tenant multi-cloud manager — AWS, Azure & GCP. Segments: Compute Engine, Storage, Networking (Shared VPC). Auth: password + SAML SSO (Google, Entra ID, Okta, Cisco).")
app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(RateLimitMiddleware)

app.include_router(auth.router, prefix="/api")
app.include_router(tenants.router, prefix="/api")
app.include_router(cloud_accounts.router, prefix="/api")
app.include_router(compute.router, prefix="/api")
app.include_router(storage.router, prefix="/api")
app.include_router(networking.router, prefix="/api")
app.include_router(saml.router, prefix="/api")
app.include_router(jobs.router, prefix="/api")


@app.get("/health")
def health():
    return {"status": "ok", "segments": ["compute-engine", "storage", "networking"], "providers": ["aws", "azure", "gcp"], "auth": ["password", "saml"]}

@app.get("/health")
def health():
    return {
        "status": "ok",
        "api_versions": ["v1"],
        "segments": ["compute-engine", "storage", "networking"],
        "providers": ["aws", "azure", "gcp"],
        "auth": ["password", "saml"],
    }
