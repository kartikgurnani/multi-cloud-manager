# SAML SSO is available in Multi Cloud Manager

Multi Cloud Manager now supports SAML 2.0 single sign-on for Google Workspace, Microsoft Entra ID, Okta, and Cisco Duo Access Gateway. Email-and-password sign-in remains available.

The login-protected frontend requires a session before users can access Compute, Storage, Networking, Cloud Accounts, or Tenant management. Administrators can configure one or more identity providers; the login page displays the providers that are configured for the deployment.

## First-login provisioning

When a user signs in through SAML for the first time, Multi Cloud Manager looks for an existing account with the same email address. If none exists, it creates an account automatically.

For a shared tenant, administrators set `SAML_DEFAULT_TENANT_ID`. New users then join that tenant with the `member` role. Without that setting, each new SSO user receives a personal tenant with the `owner` role. Existing matched users retain their current tenant and role.

## Deployment requirements

Administrators configure the service-provider entity ID and ACS URL, then provide the identity provider's entity ID, sign-in URL, and X.509 signing certificate. Existing PostgreSQL deployments need a migration for the `users.auth_provider` column. New databases create the column automatically.

SAML assertions are validated in strict mode, with signed assertions required by default. This release supports service-provider-initiated sign-in. It does not include SCIM or group-to-role mapping.

Read the [SAML SSO setup guide](../SAML_SSO.md) and [release notes](saml-sso-release-notes.md) for configuration and upgrade details.
