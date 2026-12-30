# Release notes: SAML SSO

## Added

- **SAML 2.0 single sign-on** for Google Workspace, Microsoft Entra ID, Okta, and Cisco Duo Access Gateway, alongside email-and-password sign-in.
- **Login-protected frontend.** Dashboard screens and management actions are available after authentication.
- **Just-in-time user provisioning.** On first SSO sign-in, the service matches an account by email or creates a new one. Configure `SAML_DEFAULT_TENANT_ID` to add newly provisioned users to a shared tenant with the `member` role. If unset, each new user gets a personal tenant and `owner` role.
- **Provider discovery and setup endpoints.** The login page shows only configured providers. The API exposes provider discovery, sign-in initiation, assertion consumer service (ACS), and service-provider metadata routes.
- **SAML setup documentation** with provider-specific configuration variables and instructions: [SAML SSO setup guide](../SAML_SSO.md).

## Security behavior

SAML assertions are validated with python3-saml in strict mode. Signed assertions are required by default. After validation, the service issues the application's existing JWT with the user's tenant and role claims. The callback returns the token in the URL fragment rather than the query string.

## Upgrade notes

Existing PostgreSQL databases need a migration adding `users.auth_provider` before deploying this version. Fresh databases create the column through SQLAlchemy metadata. Back up the database and apply the migration using your normal release process.

## Scope and limitations

- SSO is service-provider initiated; identity-provider initiated login is not included.
- Group or attribute-based role mapping is not included. New users assigned through `SAML_DEFAULT_TENANT_ID` receive the `member` role.
- SCIM user provisioning and deprovisioning are not included.
- Existing user matching is by email address. The existing user's tenant and role remain unchanged.
- A public SAML endpoint is available only after the deployment administrator configures the IdP values and service-provider URLs.

## Configuration

See [docs/SAML_SSO.md](../SAML_SSO.md) and `backend/.env.example` for supported environment variables. Do not commit private keys, signing certificates that are intended to be secret, or IdP credentials to the repository.
