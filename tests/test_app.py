from fastapi.testclient import TestClient
from src.app import app, activities


client = TestClient(app)


def test_get_activities():
    r = client.get("/activities")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, dict)
    assert "Basketball" in data


def test_signup_and_prevent_duplicate():
    activity = "Basketball"
    email = "tester@example.com"

    # Ensure clean state for this email
    if email in activities[activity]["participants"]:
        activities[activity]["participants"].remove(email)

    # First signup should succeed
    r1 = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert r1.status_code == 200

    # Second signup should be rejected as duplicate
    r2 = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert r2.status_code == 400
    assert "already" in r2.json().get("detail", "").lower()

    # Cleanup
    if email in activities[activity]["participants"]:
        activities[activity]["participants"].remove(email)


def test_capacity_enforced():
    tmp_activity = "__test_capacity"
    activities[tmp_activity] = {"description": "temp",
                                "schedule": "now",
                                "max_participants": 1,
                                "participants": []}

    try:
        r1 = client.post(f"/activities/{tmp_activity}/signup", params={"email": "a@x.com"})
        assert r1.status_code == 200

        r2 = client.post(f"/activities/{tmp_activity}/signup", params={"email": "b@x.com"})
        assert r2.status_code == 400
        assert "full" in r2.json().get("detail", "").lower()
    finally:
        # cleanup
        activities.pop(tmp_activity, None)
