# Authentication session timeouts

Multi Cloud Manager supports a per-tenant session lifetime. A tenant owner or administrator can open **Authentication** in the frontend and select a timeout. The supported values are 15, 30, 60, 120, 240, 480, 720, and 1440 minutes.

## Behavior

- The deployment-wide `ACCESS_TOKEN_EXPIRE_MINUTES` value (1440 by default) is used until a tenant override is saved.
- The override applies to newly issued password-registration, password-login, and SAML-login JWTs for that tenant.
- Tokens already issued retain their original expiry; changing the setting does not revoke active sessions.
- The frontend reads the JWT expiration and clears the local session at expiry. The backend continues to enforce JWT expiry on protected endpoints.
- Owners and administrators can update the tenant setting. Other signed-in roles can read the effective setting but cannot change it.

The override is stored in `tenant_auth_settings`; deployments using SQLAlchemy `create_all()` create the table automatically on startup. Existing tenant data is not rewritten.

## API

All endpoints require `Authorization: Bearer <access_token>`.

### Read the effective setting

```http
GET /api/auth/settings
```

Example response:

```json
{
  "session_timeout_minutes": 1440,
  "source": "deployment",
  "options": [15, 30, 60, 120, 240, 480, 720, 1440],
  "can_manage": true
}
```

`source` is `deployment` before an override is saved and `tenant` afterward. A nonstandard positive deployment default is also returned in `options` so it remains visible.

### Update the tenant setting

```http
PUT /api/auth/settings/session-timeout
Content-Type: application/json

{"session_timeout_minutes": 60}
```

The endpoint returns the same shape as the read endpoint, with `source: "tenant"`. A non-owner/non-admin receives `403`; an unsupported value receives `422`.

## Deployment fallback

Set `ACCESS_TOKEN_EXPIRE_MINUTES` in `backend/.env` (or the deployment environment) to configure the default for tenants without an override. For example:

```env
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```
