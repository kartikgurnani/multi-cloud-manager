from pydantic import BaseModel
from typing import Optional

class InstanceOut(BaseModel):
    id: str
    provider: str
    account_id: str
    name: str
    status: str
    region: str = ""
    zone: str = ""
    size: str = ""
    public_ip: str = ""
    private_ip: str = ""
    tags: dict = {}

class InstanceCreate(BaseModel):
    account_id: str
    region: str = ""
    zone: str = ""
    name: str
    size: str = ""
    image: str = ""
    tags: dict = {}

class ComputeStats(BaseModel):
    total: int; running: int; stopped: int
    by_provider: dict; by_region: dict
