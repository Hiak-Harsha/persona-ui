import pytest
from fastapi import HTTPException

from app.core.rate_limit import InMemoryRateLimiter
from app.core.storage import LocalStorageBackend


def test_api_key_scope_enforcement(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "scope@example.com", "username": "scope_user", "password": "StrongPassword123!", "full_name": "Scope User"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    # Create read-only API key
    key_res = client.post(
        "/api/v1/auth/api-keys",
        headers=headers,
        json={"name": "ReadOnlyKey", "scopes": ["read"]},
    )
    assert key_res.status_code == 201
    raw_key = key_res.json()["raw_key"]

    # GET succeeds
    get_res = client.get("/api/v1/profiles/me", headers={"X-API-Key": raw_key})
    assert get_res.status_code == 200

    # POST is forbidden (403)
    post_res = client.post(
        "/api/v1/projects",
        headers={"X-API-Key": raw_key},
        json={"name": "Blocked Project", "category": "saas"},
    )
    assert post_res.status_code == 403


def test_rate_limiter_429_and_storage_traversal(tmp_path):
    limiter = InMemoryRateLimiter(max_keys=5)
    limiter.check("1.2.3.4", limit=2, window_seconds=60)
    limiter.check("1.2.3.4", limit=2, window_seconds=60)
    with pytest.raises(HTTPException) as exc:
        limiter.check("1.2.3.4", limit=2, window_seconds=60)
    assert exc.value.status_code == 429

    storage = LocalStorageBackend(tmp_path / "assets")
    with pytest.raises(ValueError):
        storage._safe_path("../../etc/passwd")


def test_feedback_promotion_requires_distinct_projects_and_matching_value(client):
    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "fb@example.com", "username": "fb_user", "password": "StrongPassword123!", "full_name": "FB User"},
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

    p1 = client.post("/api/v1/projects", headers=headers, json={"name": "Proj One", "category": "saas"}).json()["id"]
    p2 = client.post("/api/v1/projects", headers=headers, json={"name": "Proj Two", "category": "analytics"}).json()["id"]

    # Same project twice should NOT suggest promotion
    r1 = client.post(
        "/api/v1/preferences/feedback",
        headers=headers,
        json={"project_id": p1, "preference_key": "navigation_style", "new_value": "command_palette"},
    )
    assert r1.status_code == 200
    assert r1.json()["suggest_global_promotion"] is False

    # Different value on second project should NOT suggest promotion
    r2 = client.post(
        "/api/v1/preferences/feedback",
        headers=headers,
        json={"project_id": p2, "preference_key": "navigation_style", "new_value": "top_bar"},
    )
    assert r2.status_code == 200
    assert r2.json()["suggest_global_promotion"] is False

    # Same value on second project SHOULD suggest promotion
    r3 = client.post(
        "/api/v1/preferences/feedback",
        headers=headers,
        json={"project_id": p2, "preference_key": "navigation_style", "new_value": "command_palette"},
    )
    assert r3.status_code == 200
    assert r3.json()["suggest_global_promotion"] is True
