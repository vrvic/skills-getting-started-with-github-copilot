import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client(monkeypatch):
    test_activities = {
        "Chess Club": {
            "description": "Learn strategies",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["current@example.edu"],
        }
    }
    monkeypatch.setattr(app_module, "activities", test_activities)
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_get_activities_returns_current_activity_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json()["Chess Club"]["participants"] == ["current@example.edu"]


def test_signup_adds_student_to_activity(client):
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "new@example.edu"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Signed up new@example.edu for Chess Club"
    }
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "current@example.edu",
        "new@example.edu",
    ]


def test_signup_rejects_duplicate_registration(client):
    response = client.post(
        "/activities/Chess Club/signup",
        params={"email": "current@example.edu"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown/signup",
        params={"email": "new@example.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_student_from_activity(client):
    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "current@example.edu"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered current@example.edu from Chess Club"
    }
    assert client.get("/activities").json()["Chess Club"]["participants"] == []


def test_unregister_removes_all_duplicate_entries(client):
    app_module.activities["Chess Club"]["participants"].append("current@example.edu")

    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "current@example.edu"},
    )

    assert response.status_code == 200
    assert client.get("/activities").json()["Chess Club"]["participants"] == []


def test_unregister_rejects_unregistered_student(client):
    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "missing@example.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_rejects_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown/signup",
        params={"email": "current@example.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
