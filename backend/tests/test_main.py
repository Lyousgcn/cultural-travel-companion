import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.session import Base, get_db
from app.core.config import settings

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)

def test_register_and_login(client):
    # Register
    response = client.post(
        f"{settings.API_V1_STR}/auth/register",
        json={"username": "testuser", "password": "testpassword", "captcha": "1234"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

    # Login
    response = client.post(
        f"{settings.API_V1_STR}/auth/login",
        json={"username": "testuser", "password": "testpassword", "captcha": "1234"}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return token

def test_kb_management(client):
    token = test_register_and_login(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Create KB
    response = client.post(
        f"{settings.API_V1_STR}/kb/",
        json={"name": "Test KB", "description": "Test Description"},
        headers=headers
    )
    assert response.status_code == 200
    kb_id = response.json()["id"]

    # List KB
    response = client.get(f"{settings.API_V1_STR}/kb/", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) > 0
