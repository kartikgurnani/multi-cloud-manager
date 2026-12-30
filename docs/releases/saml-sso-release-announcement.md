# Customer email: SAML SSO availability

**Audience:** Enterprise administrators and customer teams
**Status:** Draft; replace bracketed fields before sending

**Subject:** Multi Cloud Manager now supports SAML single sign-on

Hello [First name],

Multi Cloud Manager now supports SAML 2.0 single sign-on alongside email-and-password sign-in. Your team can authenticate through Google Workspace, Microsoft Entra ID, Okta, or Cisco Duo Access Gateway, then use the same Compute, Storage, Networking, Cloud Accounts, and Tenant management features available today.

## What’s included

The frontend now requires an authenticated session before displaying management screens. Password login and account registration remain available. SSO buttons appear only for identity providers configured by your administrator.

SAML sign-in includes just-in-time (JIT) user provisioning. On first sign-in, Multi Cloud Manager matches the SAML identity to an existing account by email. If no account matches, it creates one automatically.

For a shared organization workspace, configure `SAML_DEFAULT_TENANT_ID`. New SSO users then join that tenant with the `member` role. If this setting is not configured, each new SSO user receives a separate personal tenant and the `owner` role. Existing accounts keep their current tenant and role when their email matches.

## Security and access

The service validates SAML assertions in strict mode and requires signed assertions by default. After successful validation, it issues the same application JWT used by password login. The SSO token is returned in the URL fragment, which browsers do not send to the backend in the request.

## Enable SSO

Your administrator creates a SAML application with the identity provider, configures the service-provider entity ID and ACS URL, and adds the IdP entity ID, sign-in URL, and signing certificate to the backend configuration. Provider-specific instructions and examples are in the [SAML SSO setup guide](https://github.com/kartikgurnani/multi-cloud-manager/blob/main/docs/SAML_SSO.md).

For existing PostgreSQL deployments, add the `users.auth_provider` column through a database migration before deploying this change. Fresh databases create the column automatically.

SAML sign-in is SP-initiated. Group-to-role mapping and SCIM provisioning are not included in this release. The [release notes](https://github.com/kartikgurnani/multi-cloud-manager/blob/main/docs/releases/saml-sso-release-notes.md) list the supported scope and setup requirements.

Regards,
**Kartik Gurnani**
Multi Cloud Manager
[Website] · [Support contact]

---

## Subject line alternatives

- SAML SSO is available for Google Workspace, Entra ID, Okta, and Cisco Duo
- Configure enterprise sign-in for your Multi Cloud Manager team
- New: SAML SSO with automatic first-login account provisioning

## Short in-app announcement

**SAML SSO is available.** Sign in with Google Workspace, Microsoft Entra ID, Okta, or Cisco Duo. New users are created automatically at first sign-in. Configure `SAML_DEFAULT_TENANT_ID` to place new users in your shared tenant as members. Password login remains available.
