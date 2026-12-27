"""SAML 2.0 IdP presets for the supported identity providers.

Each preset produces a python3-saml settings dict. `acs_url`/`entity_id` are
derived from the deployment's own base URL (FRONTEND/BACKEND origin) so the
same code works locally and in production; everything IdP-specific comes
from environment variables (see backend/.env.example and docs/SAML_SSO.md).

Supported IdPs:
  google — Google Workspace (accounts.google.com SAML app)
  entra  — Microsoft Entra ID (Azure AD) enterprise app
  okta   — Okta SAML 2.0 app
  cisco  — Cisco Duo Access Gateway / Cisco Secure Access SAML app
"""
import os

def _acs(provider: str) -> str:
    base = os.environ.get("SAML_SP_BASE_URL", "http://localhost:8000").rstrip("/")
    return f"{base}/api/auth/saml/{provider}/acs"

def _entity_id() -> str:
    return os.environ.get("SAML_SP_ENTITY_ID", "multi-cloud-manager")

def _want_assertions_signed() -> bool:
    return os.environ.get("SAML_WANT_ASSERTIONS_SIGNED", "true").lower() == "true"

def _name_id_format() -> str:
    return os.environ.get("SAML_NAME_ID_FORMAT", "urn:oasis:names:tc:SAML:1.1:nameid-format:emailAddress")

def _sp_key_cert() -> tuple[str, str]:
    """Optional SP signing key/cert (PEM contents or file paths) for signed AuthnRequests."""
    key = os.environ.get("SAML_SP_PRIVATE_KEY", "")
    cert = os.environ.get("SAML_SP_CERTIFICATE", "")
    if key and os.path.exists(key):
        key = open(key).read()
    if cert and os.path.exists(cert):
        cert = open(cert).read()
    return key, cert

def _base(provider: str, idp_entity_id: str, sso_url: str, x509_cert: str) -> dict:
    key, cert = _sp_key_cert()
    sp = {
        "entityId": _entity_id(),
        "assertionConsumerService": {
            "url": _acs(provider),
            "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST",
        },
        "NameIDFormat": _name_id_format(),
        "x509cert": cert,
        "privateKey": key,
    }
    return {
        "strict": True,
        "debug": os.environ.get("SAML_DEBUG", "false").lower() == "true",
        "sp": sp,
        "idp": {
            "entityId": idp_entity_id,
            "singleSignOnService": {
                "url": sso_url,
                "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect",
            },
            "singleLogoutService": {
                "url": sso_url,
                "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect",
            },
            "x509cert": x509_cert,
        },
        "security": {
            "authnRequestsSigned": bool(key and cert),
            "wantAssertionsSigned": _want_assertions_signed(),
            "wantMessagesSigned": False,
            "wantNameId": True,
            "signMetadata": bool(key and cert),
            "nameIdEncrypted": False,
            "requestedAuthnContext": [
                "urn:oasis:names:tc:SAML:2.0:ac:classes:PasswordProtectedTransport"
            ],
        },
    }

def _env(*names, default=""):
    for n in names:
        v = os.environ.get(n, "")
        if v:
            return v
    return default

def google_settings() -> dict:
    return _base(
        "google",
        _env("GOOGLE_SAML_ENTITY_ID", default="https://accounts.google.com"),
        _env("GOOGLE_SAML_SSO_URL", default="https://accounts.google.com/o/saml2/idp?idpid=C0…"),
        _env("GOOGLE_SAML_X509_CERT"),
    )

def entra_settings() -> dict:
    tenant = _env("ENTRA_TENANT_ID", "AZURE_AD_TENANT_ID")
    return _base(
        "entra",
        _env("ENTRA_SAML_ENTITY_ID", "AZURE_AD_ENTITY_ID",
             default=f"https://sts.windows.net/{tenant}/" if tenant else ""),
        _env("ENTRA_SAML_SSO_URL", "AZURE_AD_SSO_URL",
             default=f"https://login.microsoftonline.com/{tenant}/saml2" if tenant else ""),
        _env("ENTRA_SAML_X509_CERT", "AZURE_AD_X509_CERT"),
    )

def okta_settings() -> dict:
    return _base(
        "okta",
        _env("OKTA_SAML_ENTITY_ID", default="http://www.okta.com/…"),
        _env("OKTA_SAML_SSO_URL", default="https://<your-okta-domain>.okta.com/app/<app>/sso/saml"),
        _env("OKTA_SAML_X509_CERT"),
    )

def cisco_settings() -> dict:
    return _base(
        "cisco",
        _env("CISCO_SAML_ENTITY_ID", default="https://duo-access-gateway…"),
        _env("CISCO_SAML_SSO_URL", default="https://<duo-access-gateway-host>/saml2/sp/<app>/sso"),
        _env("CISCO_SAML_X509_CERT"),
    )

PROVIDER_BUILDERS = {
    "google": google_settings,
    "entra": entra_settings,
    "okta": okta_settings,
    "cisco": cisco_settings,
}

PROVIDER_LABELS = {
    "google": "Google Workspace",
    "entra": "Microsoft Entra ID",
    "okta": "Okta",
    "cisco": "Cisco (Duo Access Gateway)",
}

def is_configured(provider: str) -> bool:
    """True when the IdP entityId, SSO URL and signing cert are all present."""
    try:
        s = PROVIDER_BUILDERS[provider]()
    except Exception:
        return False
    return bool(s["idp"]["entityId"] and s["idp"]["singleSignOnService"]["url"] and s["idp"]["x509cert"])

def configured_providers() -> list[str]:
    return [p for p in PROVIDER_BUILDERS if is_configured(p)]

def get_settings(provider: str) -> dict:
    if provider not in PROVIDER_BUILDERS:
        raise ValueError(f"unknown SAML provider: {provider}")
    return PROVIDER_BUILDERS[provider]()
