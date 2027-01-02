"""Tenant-scoped cost optimization recommendations; advisory only."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from ..database import get_db
from ..deps import get_current_user
from ..models import User
from ..services.cost_recommendations import recommend

router = APIRouter(prefix="/cost-optimization", tags=["cost-optimization"])

class ResourceSnapshot(BaseModel):
    resource_id: str = Field(min_length=1, max_length=256)
    name: str | None = Field(default=None, max_length=256)
    provider: str = Field(min_length=1, max_length=64)
    resource_type: str = Field(min_length=1, max_length=64)
    region: str | None = Field(default=None, max_length=128)
    metrics: dict = Field(default_factory=dict)
    tags: dict[str, str] = Field(default_factory=dict)

class RecommendationRequest(BaseModel):
    resources: list[ResourceSnapshot] = Field(min_length=1, max_length=500)

@router.post("/recommendations")
def get_recommendations(body: RecommendationRequest,
                        user: User = Depends(get_current_user),
                        db: Session = Depends(get_db)):
    results = []
    for resource in body.resources:
        item = resource.model_dump()
        results.append({"resource_id": item["resource_id"], "provider": item["provider"],
                        "resource_type": item["resource_type"],
                        "recommendations": recommend(item)})
    return {"tenant_id": user.tenant_id, "mode": "advisory",
            "recommendations": results,
            "disclaimer": "No resources are modified. Validate provider pricing, peak usage, SLAs, backups and data-retention requirements before acting."}
