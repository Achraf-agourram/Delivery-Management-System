from sqlalchemy import select

from app.modules.auth.models import User
from app.modules.auth.enums import UserRole
from app.modules.clients.models import Client

from app.core.security import verify_password


def test_register_creates_client_account(api_client, db):

    payload = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
        "password": "SecurePassword123!",
        "phone": "0612345678",
        "address": "Casablanca, Morocco"
    }

    response = api_client.post(
        "/api/v1/auth/register",
        json=payload
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "john@example.com"
    assert data["role"] == "CLIENT_EXPEDITEUR"
    assert "hashed_password" not in data

    user = db.scalar(
        select(User).where(User.email == "john@example.com")
    )

    assert user is not None
    assert user.role == UserRole.CLIENT_EXPEDITEUR

    assert verify_password(
        "SecurePassword123!",
        user.hashed_password
    )

    client_profile = db.scalar(
        select(Client).where(Client.user_id == user.id)
    )

    assert client_profile is not None
    assert client_profile.first_name == "John"


def test_registration_rejects_role_escalation(api_client):

    payload = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "john2@example.com",
        "password": "SecurePassword123!",
        "phone": "0612345678",
        "address": "Casablanca, Morocco",
        "role": "GESTIONNAIRE"
    }

    response = api_client.post(
        "/api/v1/auth/register",
        json=payload
    )

    assert response.status_code == 422


def test_register_rejects_duplicate_email(api_client):

    payload = {
        "first_name": "John",
        "last_name": "Doe",
        "email": "duplicate@example.com",
        "password": "SecurePassword123!",
        "phone": "0612345678",
        "address": "Casablanca, Morocco"
    }

    first_response = api_client.post(
        "/api/v1/auth/register",
        json=payload
    )

    second_response = api_client.post(
        "/api/v1/auth/register",
        json=payload
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_returns_access_token(api_client, make_user):

    make_user(
        UserRole.CLIENT_EXPEDITEUR,
        email="login@example.com",
        password="Password123!"
    )

    response = api_client.post(
        "/api/v1/auth/login",
        data={
            "username": "login@example.com",
            "password": "Password123!"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 900


def test_login_rejects_invalid_password(api_client, make_user):

    make_user(
        UserRole.CLIENT_EXPEDITEUR,
        email="login@example.com"
    )

    response = api_client.post(
        "/api/v1/auth/login",
        data={
            "username": "login@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401


def test_inactive_user_cannot_login(api_client, make_user):

    make_user(
        UserRole.CLIENT_EXPEDITEUR,
        email="inactive@example.com",
        is_active=False
    )

    response = api_client.post(
        "/api/v1/auth/login",
        data={
            "username": "inactive@example.com",
            "password": "Password123!"
        }
    )

    assert response.status_code == 403


def test_get_current_user(api_client, make_user, auth_headers):

    user = make_user(
        UserRole.CLIENT_EXPEDITEUR,
        email="me@example.com"
    )

    response = api_client.get(
        "/api/v1/auth/me",
        headers=auth_headers(user)
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == user.id
    assert data["email"] == user.email
    assert data["role"] == "CLIENT_EXPEDITEUR"


def test_get_current_user_requires_authentication(api_client):

    response = api_client.get("/api/v1/auth/me")

    assert response.status_code == 401