import os
os.environ["SECRET_KEY"] = "test-secret-key-for-unit-tests-only-1234"
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine

@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)
    yield

@pytest.fixture
def client(): return TestClient(app)

@pytest.fixture
def auth(client):
    r = client.post("/api/auth/register", json={"email": "owner@acme.test", "password": "secret123", "full_name": "Acme Owner"})
    assert r.status_code == 200, r.text
    data = r.json()
    return {"headers": {"Authorization": f"Bearer {data['access_token']}"}, **data}
