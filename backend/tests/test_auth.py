from fastapi.testclient import TestClient
from app.main import app

def test_register_login_and_me():
    client = TestClient(app)
    email = "owner@example.com"
    response = client.post("/api/v1/auth/register", json={"email": email, "full_name": "Owner", "password": "StrongPass123!", "organization_name": "AgroCult Demo"})
    assert response.status_code == 201
    token = response.json()["access_token"]
    assert token
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["role"] == "owner"
    login = client.post("/api/v1/auth/login", json={"email": email, "password": "StrongPass123!"})
    assert login.status_code == 200
    assert login.json()["user"]["email"] == email

def test_auth_rejects_bad_credentials():
    client = TestClient(app)
    response = client.post("/api/v1/auth/login", json={"email": "missing@example.com", "password": "wrong"})
    assert response.status_code == 401
