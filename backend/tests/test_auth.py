def test_register_login_me(client, auth_headers):
    r = client.get("/api/auth/me", headers=auth_headers); assert r.status_code == 200; assert r.json()["email"] == "test@example.com"
def test_login_wrong_password(client, auth_headers):
    assert client.post("/api/auth/login", json={"email": "test@example.com", "password": "wrong"}).status_code == 401
def test_me_without_token(client):
    assert client.get("/api/auth/me").status_code == 401
def test_duplicate_register(client, auth_headers):
    assert client.post("/api/auth/register", json={"email": "test@example.com", "password": "Password123"}).status_code == 409
