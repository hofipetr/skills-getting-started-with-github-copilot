import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


@pytest.fixture
def participant_cleanup():
    participants = activities["Soccer Club"]["participants"]
    original_participants = participants.copy()
    yield participants
    participants[:] = original_participants


def test_remove_participant_updates_activity(participant_cleanup):
    email = "student@mergington.edu"
    participant_cleanup.append(email)

    response = client.delete(
        "/activities/Soccer Club/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Unregistered student@mergington.edu from Soccer Club"}
    assert email not in client.get("/activities").json()["Soccer Club"]["participants"]


def test_remove_missing_participant_returns_not_found(participant_cleanup):
    response = client.delete(
        "/activities/Soccer Club/signup",
        params={"email": "missing@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_remove_from_unknown_activity_returns_not_found():
    response = client.delete(
        "/activities/Unknown Club/signup",
        params={"email": "student@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"