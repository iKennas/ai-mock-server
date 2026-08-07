from fastapi.testclient import TestClient

from aimock.server import create_app


SPEC = "tests/fixtures/pets.yaml"


def test_list_pets_route():
    client = TestClient(create_app(SPEC))
    resp = client.get("/pets")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert data[0]["id"]
    assert data[0]["name"]


def test_get_pet_route():
    client = TestClient(create_app(SPEC))
    resp = client.get("/pets/42")
    assert resp.status_code == 200
    pet = resp.json()
    assert pet["status"] in {"available", "pending", "sold"}


def test_get_user_route():
    client = TestClient(create_app(SPEC))
    resp = client.get("/users/abc")
    assert resp.status_code == 200
    user = resp.json()
    assert "@" in user["email"]


def test_routes_meta():
    client = TestClient(create_app(SPEC))
    resp = client.get("/__aimock/routes")
    assert resp.status_code == 200
    routes = resp.json()
    assert any(r["path"] == "/pets" for r in routes)


def test_polish_stub():
    client = TestClient(create_app(SPEC, use_polish=True))
    resp = client.get("/pets/1")
    assert resp.json().get("_polished") is True
