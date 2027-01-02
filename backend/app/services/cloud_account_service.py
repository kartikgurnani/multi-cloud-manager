from sqlalchemy.orm import Session
from ..models import CloudAccount, Provider
from ..security import encrypt_credentials, decrypt_credentials
from ..providers import get_provider
from ..providers.cloud_connections import validate_cloud_connection

def create_account(db, tenant_id, provider, name, credentials, default_region="", regions=None):
    acct = CloudAccount(tenant_id=tenant_id, provider=Provider(provider), name=name,
        credentials_encrypted=encrypt_credentials(credentials),
        default_region=default_region, regions=regions or [], status="untested")
    db.add(acct); db.commit(); db.refresh(acct); return acct

def list_accounts(db: Session, tenant_id: str):
    return db.query(CloudAccount).filter(CloudAccount.tenant_id == tenant_id).all()

def get_account(db: Session, tenant_id: str, account_id: str):
    return db.query(CloudAccount).filter(
        CloudAccount.tenant_id == tenant_id, CloudAccount.id == account_id).first()

def test_account(db: Session, account) -> bool:
    provider = account.provider.value if hasattr(account.provider, "value") else str(account.provider)
    if provider in {"oci", "digitalocean", "cloudflare", "alibaba", "hetzner", "baidu", "samsung_cloud"}:
        ok = validate_cloud_connection(provider, decrypt_credentials(account.credentials_encrypted), account.default_region or "")
    else:
        ok = get_provider(account).test_connection()
    account.status = "connected" if ok else "error"
    db.commit()
    return ok
