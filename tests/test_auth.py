import pytest

@pytest.fixture
async def test_user(client):
    await client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "password": "StrongPass123!",
        "full_name": "Test User"
    })
    return "test@example.com"

@pytest.mark.asyncio
async def test_login_unverified(client, test_user):
    response = await client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "StrongPass123!"
    })
    assert response.status_code == 403

@pytest.mark.asyncio
async def test_register(client):
    response = await client.post("/api/v1/auth/register", json={
        "email": "newuser@example.com",
        "password": "StrongPass123!",
        "full_name": "Test User"
    })
    assert response.status_code == 201
    assert response.json()["detail"] == "Registration successful. Please verify your email."