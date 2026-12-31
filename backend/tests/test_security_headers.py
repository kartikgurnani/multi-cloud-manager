from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.security_headers import SecurityHeadersMiddleware


def _client(scheme="http"):
    app = FastAPI()
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/probe")
    def probe():
        return {"ok": True}

    return TestClient(app, base_url=f"{scheme}://testserver")


def test_security_headers_are_added_to_responses():
    response = _client().get("/probe")
    assert response.status_code == 200
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
    assert response.headers["permissions-policy"] == "camera=(), microphone=(), geolocation=()"


def test_hsts_is_only_added_for_https_requests():
    assert "strict-transport-security" not in _client("http").get("/probe").headers
    assert _client("https").get("/probe").headers["strict-transport-security"] == "max-age=31536000; includeSubDomains"


def test_existing_security_header_is_not_overwritten():
    app = FastAPI()
    app.add_middleware(SecurityHeadersMiddleware)

    @app.get("/custom")
    def custom():
        from fastapi.responses import Response
        return Response("ok", headers={"X-Frame-Options": "SAMEORIGIN"})

    response = TestClient(app).get("/custom")
    assert response.headers["x-frame-options"] == "SAMEORIGIN"
