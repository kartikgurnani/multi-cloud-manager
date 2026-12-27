from pydantic import BaseModel

class TenantCreate(BaseModel):
    name: str

class TenantOut(BaseModel):
    id: str; name: str; slug: str
    model_config = {"from_attributes": True}

class RegisterRequest(BaseModel):
    email: str; password: str; full_name: str = ""

class LoginRequest(BaseModel):
    email: str; password: str

class TokenResponse(BaseModel):
    access_token: str; token_type: str = "bearer"
    tenant_id: str; role: str; user_id: str

class UserOut(BaseModel):
    id: str; tenant_id: str; email: str; full_name: str; role: str
    model_config = {"from_attributes": True}

class UserCreate(BaseModel):
    email: str; password: str; full_name: str = ""; role: str = "member"
