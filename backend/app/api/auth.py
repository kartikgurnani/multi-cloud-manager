from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..schemas.tenant import RegisterRequest, LoginRequest, TokenResponse
from ..services.tenant_service import register_user
from ..security import verify_password, create_access_token
from ..models import User

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=TokenResponse)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    try:
        user = register_user(db, body.email, body.password, body.full_name)
    except ValueError as e:
        raise HTTPException(400, str(e))
    token = create_access_token(user.id, user.tenant_id, user.role.value)
    return TokenResponse(access_token=token, tenant_id=user.tenant_id, role=user.role.value, user_id=user.id)

@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == body.email).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(401, "Invalid email or password")
    token = create_access_token(user.id, user.tenant_id, user.role.value)
    return TokenResponse(access_token=token, tenant_id=user.tenant_id, role=user.role.value, user_id=user.id)
