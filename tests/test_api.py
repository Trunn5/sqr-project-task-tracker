from fastapi.testclient import TestClient


def test_list_empty(client: TestClient) -> None:
    r = client.get("/tasks/")
    assert r.status_code == 200
    assert r.json() == []


def test_create_get_list(client: TestClient) -> None:
    body = {
        "title": "a",
        "description": "d",
        "status": "open",
        "priority": "high",
    }
    r = client.post("/tasks/", json=body)
    assert r.status_code == 201
    data = r.json()
    assert data["title"] == body["title"]
    assert data["description"] == body["description"]
    assert data["status"] == body["status"]
    assert data["priority"] == body["priority"]
    assert "id" in data
    tid = data["id"]

    r = client.get(f"/tasks/{tid}")
    assert r.status_code == 200
    assert r.json()["id"] == tid

    r = client.get("/tasks/")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_update(client: TestClient) -> None:
    r = client.post(
        "/tasks/",
        json={
            "title": "x",
            "description": None,
            "status": "todo",
            "priority": "low",
        },
    )
    tid = r.json()["id"]
    r = client.put(
        f"/tasks/{tid}",
        json={"title": "y", "status": "done"},
    )
    assert r.status_code == 200
    j = r.json()
    assert j["title"] == "y"
    assert j["status"] == "done"
    assert j["priority"] == "low"


def test_delete(client: TestClient) -> None:
    r = client.post(
        "/tasks/",
        json={
            "title": "z",
            "description": None,
            "status": "todo",
            "priority": "low",
        },
    )
    tid = r.json()["id"]
    r = client.delete(f"/tasks/{tid}")
    assert r.status_code == 204
    r = client.get(f"/tasks/{tid}")
    assert r.status_code == 404


def test_get_not_found(client: TestClient) -> None:
    r = client.get("/tasks/99999")
    assert r.status_code == 404


def test_put_not_found(client: TestClient) -> None:
    r = client.put("/tasks/99999", json={"title": "n"})
    assert r.status_code == 404


def test_delete_not_found(client: TestClient) -> None:
    r = client.delete("/tasks/99999")
    assert r.status_code == 404
