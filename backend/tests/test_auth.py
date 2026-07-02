import pytest
from fastapi.testclient import TestClient

def test_user_registration_and_login(client: TestClient):
    # 1. Register a new user
    register_response = client.post(
        "/api/v1/auth/register",
        json={"email": "newuser@arenalai.com", "password": "newpassword123", "role": "user"}
    )
    assert register_response.status_code == 201
    data = register_response.json()
    assert data["email"] == "newuser@arenalai.com"
    assert "id" in data
    
    # 2. Duplicate registration should fail
    duplicate_res = client.post(
        "/api/v1/auth/register",
        json={"email": "newuser@arenalai.com", "password": "differentpass", "role": "user"}
    )
    assert duplicate_res.status_code == 400
    
    # 3. Login with credentials
    login_response = client.post(
        "/api/v1/auth/login",
        data={"username": "newuser@arenalai.com", "password": "newpassword123"}
    )
    assert login_response.status_code == 200
    tokens = login_response.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"
    
    # 4. Access protected profile endpoint
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    me_response = client.get("/api/v1/auth/me", headers=headers)
    assert me_response.status_code == 200
    profile = me_response.json()
    assert profile["email"] == "newuser@arenalai.com"
    assert profile["role"] == "user"
