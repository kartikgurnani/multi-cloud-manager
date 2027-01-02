"""Tenant-scoped service layer for GCP Fraud Defense (reCAPTCHA Enterprise)."""
from sqlalchemy.orm import Session

from ..models import CloudAccount
from ..providers.gcp_fraud_defense import GcpFraudDefenseProvider
from ..security import decrypt_credentials


def get_gcp_fraud_defense_provider(db: Session, tenant_id: str, account_id: str) -> GcpFraudDefenseProvider:
    account = (
        db.query(CloudAccount)
        .filter(CloudAccount.id == account_id, CloudAccount.tenant_id == tenant_id)
        .first()
    )
    if account is None:
        raise LookupError("GCP cloud account not found.")
    provider = account.provider.value if hasattr(account.provider, "value") else str(account.provider)
    if provider != "gcp":
        raise ValueError("Fraud Defense is currently supported only for Google Cloud (gcp) accounts.")
    return GcpFraudDefenseProvider(
        account.id,
        decrypt_credentials(account.credentials_encrypted),
        account.default_region or "",
    )
