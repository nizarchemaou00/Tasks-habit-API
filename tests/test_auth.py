def test_register_success(client, user_data):
    response = client.post("/auth/register", json=user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "id" in data
    assert "hashed_password" not in data


def test_register_duplicate_username(client, user_data, registered_user):
    dup = {**user_data, "email": "different@example.com"}
    response = client.post("/auth/register", json=dup)
    assert response.status_code == 400
    assert "Username already taken" in response.json()["detail"]


def test_register_duplicate_email(client, user_data, registered_user):
    dup = {**user_data, "username": "differentuser"}
    response = client.post("/auth/register", json=dup)
    assert response.status_code == 400
    assert "Email already registered" in response.json()["detail"]


def test_register_invalid_email(client):
    response = client.post("/auth/register", json={
        "username": "user1", "email": "not-an-email", "password": "password123",
    })
    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post("/auth/register", json={
        "username": "user1", "email": "a@b.com", "password": "12345",
    })
    assert response.status_code == 422


def test_login_success(client, user_data, registered_user):
    response = client.post("/auth/login", data={
        "username": user_data["username"], "password": user_data["password"],
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, user_data, registered_user):
    response = client.post("/auth/login", data={
        "username": user_data["username"], "password": "wrongpassword",
    })
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post("/auth/login", data={
        "username": "ghost", "password": "password",
    })
    assert response.status_code == 401


def test_get_me(client, auth_headers, user_data):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["username"] == user_data["username"]


def test_get_me_no_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_get_me_invalid_token(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer invalidtoken"})
    assert response.status_code == 401
