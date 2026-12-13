from app.models import User


def test_register_user_success(client, db_session):
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Alice Smith",
            "email": "alice@example.com",
            "password": "StrongPassword123!",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "alice@example.com"
    assert data["name"] == "Alice Smith"
    assert data["role"] == "user"
    assert "password" not in data
    assert "hashed_password" not in data

    # Password must never be stored as plain text
    db_user = db_session.query(User).filter(User.email == "alice@example.com").first()
    assert db_user is not None
    assert db_user.hashed_password != "StrongPassword123!"
    assert db_user.hashed_password.startswith("$2")


def test_register_duplicate_email_rejected(client):
    payload = {
        "name": "Bob",
        "email": "bob@example.com",
        "password": "Password123!",
    }
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/api/auth/register", json=payload)
    assert res2.status_code == 409
    assert "already" in res2.json()["detail"].lower()


def test_register_invalid_email_and_short_password(client):
    res_email = client.post(
        "/api/auth/register",
        json={"name": "Bad Email", "email": "not-an-email", "password": "Password123!"},
    )
    assert res_email.status_code == 422

    res_pwd = client.post(
        "/api/auth/register",
        json={"name": "Short Pwd", "email": "short@example.com", "password": "123"},
    )
    assert res_pwd.status_code == 422


def test_login_success_returns_jwt(client):
    client.post(
        "/api/auth/register",
        json={"name": "Charlie", "email": "charlie@example.com", "password": "Password123!"},
    )
    response = client.post(
        "/api/auth/login",
        json={"email": "charlie@example.com", "password": "Password123!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "charlie@example.com"
    assert data["user"]["role"] == "user"


def test_login_invalid_credentials_returns_401(client):
    client.post(
        "/api/auth/register",
        json={"name": "Charlie", "email": "charlie@example.com", "password": "Password123!"},
    )
    res_wrong_pwd = client.post(
        "/api/auth/login",
        json={"email": "charlie@example.com", "password": "WrongPassword!"},
    )
    assert res_wrong_pwd.status_code == 401

    res_no_user = client.post(
        "/api/auth/login",
        json={"email": "nobody@example.com", "password": "Password123!"},
    )
    assert res_no_user.status_code == 401


def test_get_current_user_requires_valid_token(client, user_headers):
    res_unauth = client.get("/api/auth/me")
    assert res_unauth.status_code == 401

    res_auth = client.get("/api/auth/me", headers=user_headers)
    assert res_auth.status_code == 200
    assert res_auth.json()["email"] == "user@example.com"
