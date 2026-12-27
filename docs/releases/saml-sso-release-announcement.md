# Release Announcement Email — SAML SSO Launch

> Internal copy. Plain-text body is ready to paste into your mail tool or product-announcement list; adjust the bracketed merge fields before sending. Subject-line alternatives are listed at the end.

---

**From:** Kartik Gurnani — Multi Cloud Manager <[sender email]>
**To:** [Customer contacts]
**Subject:** New: SAML SSO sign-in is here — Google, Microsoft Entra ID, Okta & Cisco

---

Hello [First name],

We're pleased to announce that Multi Cloud Manager now supports **SAML 2.0 single sign-on**, alongside the email-and-password login you already use. Your team can sign in with the identity provider you already trust — no extra passwords to manage, and no change to how you work once you're in.

## What's new

**One login page, two ways in**
The dashboard is now protected by a dedicated login page. Every action — Compute, Storage, Networking, Cloud Accounts and Tenants — sits behind your session. Sign in with your email and password, or choose your identity provider:

- **Google Workspace**
- **Microsoft Entra ID** (Azure AD)
- **Okta**
- **Cisco** (Duo Access Gateway)

Only the providers your workspace has configured appear as buttons, so the login page always shows exactly the options your organization has enabled. Password login keeps working exactly as before.

**Automatic account creation with JIT provisioning**
When someone signs in with SSO for the first time, their account is created automatically — there's no manual invitation or admin step. If their email already matches an existing user, they sign straight into that account. Otherwise, they're provisioned for you: in your organization's tenant when one is designated, or in a new personal workspace where they're the owner. Roles and tenant isolation work exactly as they do today, so permissions never change based on how someone signed in.

**Built to enterprise security standards**
- Assertions are validated with strict signature, audience and expiry checks before any session is issued.
- Your session token is delivered in a way that never appears in server logs.
- SSO-only accounts have no usable password, so there's no password to guess or reuse — authentication stays with your identity provider.

## Getting started

SSO is configured by your workspace admin in a few steps: create a SAML app in your identity provider, copy across its entity ID, sign-on URL and certificate, and restart the service. The sign-in button then appears automatically. Step-by-step instructions for each provider are in our [SAML SSO guide](https://github.com/kartikgurnani/multi-cloud-manager/blob/main/docs/SAML_SSO.md), and there's a short [slide overview of the feature](https://github.com/kartikgurnani/multi-cloud-manager/blob/main/docs/presentations/saml-sso-pr4-slides.pptx) if you'd like the two-minute version.

If you run a self-hosted deployment on PostgreSQL, please note the one-time database note in the guide before upgrading.

## Thank you

SSO has been one of the most requested capabilities since launch, and we're glad to ship it. As always, we'd love your feedback — reply to this email or open an issue on [GitHub](https://github.com/kartikgurnani/multi-cloud-manager/issues) and tell us how it works for your team.

Warm regards,
**Kartik Gurnani**
Multi Cloud Manager
[website] · [support email]

---

*You're receiving this because you use Multi Cloud Manager. If you'd prefer not to receive product updates, reply and let us know.*

---

## Subject-line alternatives

1. New: SAML SSO is live — sign in with Google, Entra ID, Okta or Cisco
2. Multi Cloud Manager now supports enterprise SSO (and accounts create themselves)
3. Introducing SAML single sign-on with automatic provisioning

## Shorter version (for in-app banner or changelog)

**SAML SSO is here.** Sign in to Multi Cloud Manager with Google Workspace, Microsoft Entra ID, Okta or Cisco — new teammates are provisioned automatically on first sign-in. Password login is unchanged.
