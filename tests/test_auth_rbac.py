from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


def login(username: str, password: str) -> str:
    response = client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200
    return response.json()["token"]


def test_login_and_auth_me_round_trip():
    token = login("clubadmin1", "clubpass")

    me_response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["user"]["role"] == "club_admin"



def test_signup_requires_authentication():
    response = client.post("/activities/Chess Club/signup?email=tester@school.edu")
    assert response.status_code == 401



def test_student_cannot_call_protected_management_endpoint():
    student_token = login("student1", "studentpass")

    response = client.post(
        "/activities/Chess Club/signup?email=studenttarget@school.edu",
        headers={"Authorization": f"Bearer {student_token}"},
    )
    assert response.status_code == 403



def test_club_admin_can_signup_student():
    activity_name = "Chess Club"
    email = "newstudent@school.edu"
    club_admin_token = login("clubadmin1", "clubpass")

    if email in activities[activity_name]["participants"]:
        activities[activity_name]["participants"].remove(email)

    response = client.post(
        f"/activities/{activity_name}/signup?email={email}",
        headers={"Authorization": f"Bearer {club_admin_token}"},
    )

    assert response.status_code == 200
    assert email in activities[activity_name]["participants"]

    activities[activity_name]["participants"].remove(email)
