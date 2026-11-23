from fastapi.testclient import TestClient

from server.main import app


client = TestClient(app)


def test_health_and_documentation():
    assert client.get("/health").status_code == 200
    assert client.get("/docs").status_code == 200


def test_create_list_and_score_match():
    response = client.post("/matches", json={
        "match_id": 101,
        "home_team": "Ceará",
        "away_team": "Fortaleza",
    })
    assert response.status_code == 201
    assert response.json()["home_score"] == 0

    response = client.get("/matches/101")
    assert response.status_code == 200
    assert response.json()["away_team"] == "Fortaleza"


def test_register_goal_updates_score_and_history():
    client.post("/matches", json={
        "match_id": 102,
        "home_team": "Ceará",
        "away_team": "Fortaleza",
    })

    response = client.post("/matches/102/events", json={
        "event_id": 1001,
        "event_type": "GOL",
        "description": "Gol de cabeça",
        "team": "Ceará",
    })
    assert response.status_code == 201

    score = client.get("/matches/102/score").json()
    assert score["home_score"] == 1

    events = client.get("/matches/102/events")
    assert events.status_code == 200
    assert len(events.json()) == 1


def test_errors_for_unknown_match_and_duplicate_match():
    assert client.get("/matches/9999").status_code == 404

    duplicate = client.post("/matches", json={
        "match_id": 101,
        "home_team": "Ceará",
        "away_team": "Fortaleza",
    })
    assert duplicate.status_code == 409
