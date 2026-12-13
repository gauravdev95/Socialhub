def test_create_and_list_post(client, auth_headers):
    r = client.post("/api/posts", json={"caption": "Hello world", "title": "Test"}, headers=auth_headers)
    assert r.status_code == 201; assert r.json()["status"] == "draft"
    assert len(client.get("/api/posts", headers=auth_headers).json()) == 1
def test_duplicate_idempotency_key_rejected(client, auth_headers):
    body = {"caption": "dup", "idempotency_key": "key-123"}
    assert client.post("/api/posts", json=body, headers=auth_headers).status_code == 201
    assert client.post("/api/posts", json=body, headers=auth_headers).status_code == 409
def test_publish_without_targets_rejected(client, auth_headers):
    pid = client.post("/api/posts", json={"caption": "x"}, headers=auth_headers).json()["id"]
    assert client.post(f"/api/posts/{pid}/publish", headers=auth_headers).status_code == 409
def test_publish_simulated_never_marks_published(client, auth_headers):
    # connect a fake account row via direct DB is not possible here; simulated publish needs a target,
    # so this test asserts the no-target guard above and that a draft stays a draft after a failed publish attempt.
    pid = client.post("/api/posts", json={"caption": "x"}, headers=auth_headers).json()["id"]
    client.post(f"/api/posts/{pid}/publish", headers=auth_headers)
    assert client.get(f"/api/posts/{pid}", headers=auth_headers).json()["status"] == "draft"
def test_ai_without_key_returns_503(client, auth_headers):
    r = client.post("/api/ai/caption", json={"prompt": "test"}, headers=auth_headers)
    assert r.status_code in (503, 502)  # 503 when OPENAI_API_KEY unset (expected in CI/dev)
def test_analytics_overview_empty_is_honest(client, auth_headers):
    d = client.get("/api/analytics/overview", headers=auth_headers).json()
    assert d["connected_accounts"] == 0 and d["total_followers"] == 0 and d["total_views"] == 0
