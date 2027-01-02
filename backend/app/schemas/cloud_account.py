from pydantic import BaseModel, Field, field_validator

SUPPORTED_PROVIDERS = {"aws", "azure", "gcp", "oci", "digitalocean", "cloudflare", "alibaba", "hetzner", "baidu", "samsung_cloud"}

class CloudAccountCreate(BaseModel):
    provider: str
    name: str = Field(min_length=1, max_length=120)
    credentials: dict
    default_region: str = ""
    regions: list[str] = Field(default_factory=list)

    @field_validator("provider")
    @classmethod
    def validate_provider(cls, value: str) -> str:
        value = value.strip().lower()
        if value not in SUPPORTED_PROVIDERS:
            raise ValueError(f"provider must be one of: {', '.join(sorted(SUPPORTED_PROVIDERS))}")
        return value

class CloudAccountOut(BaseModel):
    id: str
    tenant_id: str
    provider: str
    name: str
    default_region: str
    regions: list = []
    status: str
    model_config = {"from_attributes": True}
