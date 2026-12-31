# API security response headers

The API adds a baseline set of browser security headers to HTTP responses:

| Header | Value | Purpose |
|---|---|---|
| `X-Content-Type-Options` | `nosniff` | Prevent MIME-type sniffing. |
| `X-Frame-Options` | `DENY` | Prevent the API and documentation pages from being framed. |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Limit referrer information sent to other origins. |
| `Permissions-Policy` | `camera=(), microphone=(), geolocation=()` | Disable browser capabilities the control plane does not require. |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | Tell browsers to use HTTPS for one year after a successful HTTPS response. |

HSTS is emitted only when the ASGI request scheme is HTTPS. In deployments behind a reverse proxy or load balancer, configure the proxy so the application receives the correct HTTPS scheme; do not enable HSTS on a plain-HTTP deployment.

These headers are defense in depth. They do not replace TLS, authentication, authorization, input validation, secure cookie configuration, or a deployment-specific Content Security Policy.
