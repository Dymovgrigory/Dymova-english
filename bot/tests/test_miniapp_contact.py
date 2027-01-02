import hashlib
import hmac
import time

import pytest
from fastapi.testclient import TestClient

from app import crm_store, main, memory
from app.config import settings
from app.miniapp_auth import MiniAppIdentity


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", str(tmp_path / "crm.db"))
    monkeypatch.setattr(settings, "STATE_FILE", "")
    memory._store = None
    crm_store.reset()
    main._hits.clear()
    yield TestClient(main.app)
    memory._store = None
    crm_store.reset()
    main._hits.clear()


def test_guest_can_share_phone_without_access_to_other_contacts(client):
    guest = "miniapp-" + "a" * 32
    response = client.post("/api/miniapp/contact", json={"guest_session_id": guest, "phone": "8 926 555-26-71"})
    assert response.status_code == 200 and response.json()["ok"]
    customer = crm_store.find_conversation("web", "web:" + guest)
    assert crm_store.get_customer(customer["customer_id"])["phone"] == "+79265552671"
    assert client.get("/api/miniapp/contact").status_code == 401
    assert client.post("/api/miniapp/contact", json={"guest_session_id": "tg:123", "phone": "+79265552671"}).status_code == 401


def test_max_contact_proof_is_checked(client, monkeypatch):
    monkeypatch.setattr(settings, "MAX_BOT_TOKEN", "test-max-token")
    monkeypatch.setattr(main, "_identity_from_request", lambda request: MiniAppIdentity("123", "max"))
    date = str(int(time.time()))
    raw = f"authDate={date}\nphone=79265552671\nuserId=123"
    digest = hmac.new(b"test-max-token", raw.encode(), hashlib.sha256).hexdigest()
    proof = {"authDate": date, "phone": "+79265552671", "hash": digest}
    assert client.post("/api/miniapp/contact", json={"phone": "+79265552671", "proof": proof}).status_code == 200
    proof["hash"] = "invalid"
    assert client.post("/api/miniapp/contact", json={"phone": "+79265552671", "proof": proof}).status_code == 400
    assert client.get("/api/miniapp/contact").json()["phone"] == "+79265552671"
