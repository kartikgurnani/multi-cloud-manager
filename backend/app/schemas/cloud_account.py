from pydantic import BaseModel
from typing import Optional

class CloudAccountCreate(BaseModel):
    provider: str  # aws | azure | gcp
    name: str
    credentials: dict  # provider-specific, encrypted at rest, never echoed back
    default_region: str = ""
    regions: list[str] = []

class CloudAccountOut(BaseModel):
    id: str; tenant_id: str; provider: str; name: str
    default_region: str; regions: list = []; status: str
    model_config = {"from_attributes": True}
