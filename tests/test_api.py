from fastapi.testclient import TestClient

from api.app import app


client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


def test_resume_parser():

    response = client.post(
        "/parse/resume",
        params={
            "resume": "I have experience in Python and SQL."
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["type"] == "resume"
    assert isinstance(data["skills"], list)


def test_job_parser():

    response = client.post(
        "/parse/job",
        params={
            "job_description":
            "Looking for Python and SQL skills."
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["type"] == "job_description"


def test_match_endpoint():

    response = client.post(
        "/match",
        json={
            "resume":
            "I have experience with Python, SQL and Excel.",

            "job_description":
            "Looking for Python, SQL and Power BI."
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "candidate_skills" in data
    assert "required_skills" in data
    assert "match_result" in data

    assert "match_score" in data["match_result"]
    assert "matched_skills" in data["match_result"]
    assert "missing_skills" in data["match_result"]
    assert "reason" in data["match_result"]