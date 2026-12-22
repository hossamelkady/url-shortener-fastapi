import pytest
from fastapi.testclient import TestClient

import database
from main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", str(tmp_path / "test.db"))
    with TestClient(app) as c:
        yield c


def test_shorten_and_redirect(client):
    r = client.post("/shorten", json={"url": "https://example.com/a/very/long/path"})
    assert r.status_code == 201
    code = r.json()["code"]
    assert len(code) == 6

    r = client.get(f"/{code}", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"] == "https://example.com/a/very/long/path"


def test_clicks_are_counted(client):
    client.post("/shorten", json={"url": "https://example.com", "custom_code": "promo"})
    client.get("/promo", follow_redirects=False)
    client.get("/promo", follow_redirects=False)
    assert client.get("/stats/promo").json()["clicks"] == 2


def test_custom_code_already_taken(client):
    body = {"url": "https://example.com", "custom_code": "taken"}
    assert client.post("/shorten", json=body).status_code == 201
    assert client.post("/shorten", json=body).status_code == 409


def test_invalid_url_is_rejected(client):
    r = client.post("/shorten", json={"url": "not-a-url"})
    assert r.status_code == 422


def test_unknown_code_returns_404(client):
    assert client.get("/nope42", follow_redirects=False).status_code == 404
