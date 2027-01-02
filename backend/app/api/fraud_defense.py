"""API routes for Google Cloud Platform Fraud Defense (reCAPTCHA Enterprise)."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user, require_write_role
from ..models import User
from ..schemas.fraud_defense import (
    FraudDefenseAnnotationCreate,
    FraudDefenseAnnotationOut,
    FraudDefenseAssessmentCreate,
    FraudDefenseAssessmentOut,
    FraudDefenseKeyOut,
    FraudDefenseMetricsOut,
)
from ..services.fraud_defense_service import get_gcp_fraud_defense_provider

router = APIRouter(prefix="/gcp/fraud-defense", tags=["gcp-fraud-defense"])


@router.get("/keys", response_model=list[FraudDefenseKeyOut])
def list_keys(
    account_id: str = Query(..., min_length=1),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        provider = get_gcp_fraud_defense_provider(db, user.tenant_id, account_id)
        return provider.list_keys()
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from None


@router.get("/keys/{site_key}/metrics", response_model=FraudDefenseMetricsOut)
def get_key_metrics(
    site_key: str,
    account_id: str = Query(..., min_length=1),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        provider = get_gcp_fraud_defense_provider(db, user.tenant_id, account_id)
        return provider.get_metrics(site_key)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from None


@router.post("/assessments", response_model=FraudDefenseAssessmentOut)
def create_assessment(
    body: FraudDefenseAssessmentCreate,
    user: User = Depends(require_write_role),
    db: Session = Depends(get_db),
):
    try:
        provider = get_gcp_fraud_defense_provider(db, user.tenant_id, body.account_id)
        return provider.create_assessment(
            site_key=body.site_key,
            token=body.token,
            expected_action=body.expected_action,
            user_ip_address=body.user_ip_address,
            user_agent=body.user_agent,
            hashed_account_id=body.hashed_account_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from None


@router.post("/assessments/annotate", response_model=FraudDefenseAnnotationOut)
def annotate_assessment(
    body: FraudDefenseAnnotationCreate,
    user: User = Depends(require_write_role),
    db: Session = Depends(get_db),
):
    try:
        provider = get_gcp_fraud_defense_provider(db, user.tenant_id, body.account_id)
        return provider.annotate_assessment(
            assessment_name=body.assessment_name,
            annotation=body.annotation,
            reasons=body.reasons,
            hashed_account_id=body.hashed_account_id,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from None
