from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import Base, engine
from .api import auth, tenants, cloud_accounts, compute, storage

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="0.2.0",
              description="Multi-tenant multi-cloud manager — AWS, Azure & GCP. Segments: Compute Engine, Storage.")
app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(auth.router, prefix="/api")
app.include_router(tenants.router, prefix="/api")
app.include_router(cloud_accounts.router, prefix="/api")
app.include_router(compute.router, prefix="/api")
app.include_router(storage.router, prefix="/api")

@app.get("/health")
def health(): return {"status": "ok", "segments": ["compute-engine", "storage"], "providers": ["aws", "azure", "gcp"]}
