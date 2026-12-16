from datetime import datetime

from schoolapi import create_app, routes

# du lundi au vendredi 8h-17h, pas de cours le week-end
SCHEDULE_ALICE = [{"arrival": "08:00", "departure": "17:00"}] * 5 + [None, None]
# du lundi au vendredi 10h-18h
SCHEDULE_BOB = [{"arrival": "10:00", "departure": "18:00"}] * 5 + [None, None]


def set_now(monkeypatch, value):
    # on fixe l'heure de "réception de la demande"
    monkeypatch.setattr(routes, "get_now", lambda: value)


def create_school_with_students(client):
    response = client.post('/school', json={"name": "EPSI Paris"})
    school_id = response.json["school_id"]
    client.post(f'/school/{school_id}/student',
                json={"lastname": "Martin", "firstname": "Alice", "schedule": SCHEDULE_ALICE})
    client.post(f'/school/{school_id}/student',
                json={"lastname": "Durand", "firstname": "Bob", "schedule": SCHEDULE_BOB})
    return school_id


def test_config():
    assert create_app({'TESTING': True, 'DATABASE': ':memory:'}).testing


def test_root_app(client):
    response = client.get('/')
    assert "resources" in response.json


def test_create_school(client):
    response = client.post('/school', json={"name": "EPSI Paris"})
    assert response.status_code == 201
    assert response.json["name"] == "EPSI Paris"
    assert "resources" in response.json


def test_create_school_without_name(client):
    response = client.post('/school', json={})
    assert response.status_code == 400


def test_create_student(client):
    school_id = client.post('/school', json={"name": "EPSI Paris"}).json["school_id"]
    response = client.post(f'/school/{school_id}/student',
                           json={"lastname": "Martin", "firstname": "Alice", "schedule": SCHEDULE_ALICE})
    assert response.status_code == 201
    assert response.json["firstname"] == "Alice"
    assert len(response.json["schedule"]) == 5
    assert response.json["schedule"][0]["day"] == "lundi"


def test_create_student_unknown_school(client):
    response = client.post('/school/999/student',
                           json={"lastname": "Martin", "firstname": "Alice", "schedule": SCHEDULE_ALICE})
    assert response.status_code == 404


def test_create_student_bad_schedule(client):
    school_id = client.post('/school', json={"name": "EPSI Paris"}).json["school_id"]
    # seulement 3 jours
    response = client.post(f'/school/{school_id}/student',
                           json={"lastname": "Martin", "firstname": "Alice", "schedule": SCHEDULE_ALICE[:3]})
    assert response.status_code == 400
    # mauvais format d'heure
    bad = [{"arrival": "8h", "departure": "17:00"}] * 7
    response = client.post(f'/school/{school_id}/student',
                           json={"lastname": "Martin", "firstname": "Alice", "schedule": bad})
    assert response.status_code == 400
    # départ avant l'arrivée
    bad = [{"arrival": "17:00", "departure": "08:00"}] * 7
    response = client.post(f'/school/{school_id}/student',
                           json={"lastname": "Martin", "firstname": "Alice", "schedule": bad})
    assert response.status_code == 400


def test_in_and_out_morning(client, monkeypatch):
    school_id = create_school_with_students(client)
    # mercredi 9h : Alice est arrivée, Bob pas encore
    set_now(monkeypatch, datetime(2026, 12, 16, 9, 0))

    response = client.get(f'/school/{school_id}/in')
    assert response.json["count"] == 1
    assert response.json["students"][0]["firstname"] == "Alice"
    assert response.json["day"] == "mercredi"

    response = client.get(f'/school/{school_id}/out')
    assert response.json["count"] == 1
    assert response.json["students"][0]["firstname"] == "Bob"


def test_in_and_out_evening(client, monkeypatch):
    school_id = create_school_with_students(client)
    # mercredi 17h30 : Alice est partie, Bob est encore là
    set_now(monkeypatch, datetime(2026, 12, 16, 17, 30))

    response = client.get(f'/school/{school_id}/in')
    assert response.json["count"] == 1
    assert response.json["students"][0]["firstname"] == "Bob"


def test_departure_time_exactly(client, monkeypatch):
    school_id = create_school_with_students(client)
    # à 17h00 pile Alice est considérée comme partie
    set_now(monkeypatch, datetime(2026, 12, 16, 17, 0))
    response = client.get(f'/school/{school_id}/out')
    assert [s["firstname"] for s in response.json["students"]] == ["Alice"]


def test_weekend(client, monkeypatch):
    school_id = create_school_with_students(client)
    # samedi : personne
    set_now(monkeypatch, datetime(2026, 12, 19, 11, 0))
    assert client.get(f'/school/{school_id}/in').json["count"] == 0
    assert client.get(f'/school/{school_id}/out').json["count"] == 2


def test_presence_unknown_school(client):
    assert client.get('/school/999/in').status_code == 404
    assert client.get('/school/999/out').status_code == 404
