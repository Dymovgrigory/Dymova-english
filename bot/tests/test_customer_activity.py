"""Видимые действия клиента сохраняются отдельно от текста переписки."""
import pytest
from fastapi.testclient import TestClient

from app import crm_store, main
from app import memory
from app.config import settings


@pytest.fixture(autouse=True)
def isolated_crm(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", str(tmp_path / "crm.db"))
    monkeypatch.setattr(settings, "STATE_FILE", "")
    monkeypatch.setattr(main, "_identity_from_request", lambda *args, **kwargs: None)
    memory._store = None
    crm_store.reset()
    main._hits.clear()
    yield
    memory._store = None
    crm_store.reset()
    main._hits.clear()


def test_guest_click_is_visible_in_same_conversation():
    client = TestClient(main.app)
    session = "miniapp-" + "a" * 32
    response = client.post("/api/miniapp/event", json={
        "guest_session_id": session, "action": "Записаться онлайн", "section": "Расписание",
    })
    assert response.json() == {"ok": True}
    conv = crm_store.find_conversation("web", "web:" + session)
    rows = crm_store.get_messages(conv["id"])
    assert [(r["direction"], r["sender_type"], r["text"]) for r in rows] == [
        ("activity", "customer_activity", "Записаться онлайн"),
    ]
    assert not client.get("/api/chat/pending", params={"session_id": session}).json()["messages"]


def test_event_rejects_foreign_id_and_secrets():
    client = TestClient(main.app)
    assert client.post("/api/miniapp/event", json={
        "guest_session_id": "tg:123", "action": "Курсы",
    }).status_code == 400
    assert client.post("/api/miniapp/event", json={
        "guest_session_id": "miniapp-" + "b" * 32, "action": "https://example.org/token",
    }).status_code == 400
    assert crm_store.find_conversation("telegram", "tg:123") is None


@pytest.mark.asyncio
async def test_telegram_callback_records_label(monkeypatch):
    class Telegram:
        async def answer_callback_query(self, *args, **kwargs):
            return True

        async def send_message(self, *args, **kwargs):
            return True

    async def reply(*args, **kwargs):
        return "Расскажу о курсах"

    monkeypatch.setattr(main, "handle_message", reply)
    await main._telegram_callback({"callback_query": {
        "id": "callback-1", "message": {"chat": {"id": 321}}, "data": "menu:courses",
    }}, Telegram())
    conv = crm_store.find_conversation("telegram", "tg:321")
    rows = crm_store.get_messages(conv["id"])
    assert rows[0]["text"] == "Подобрать курс"
    assert rows[0]["sender_type"] == "customer_activity"


@pytest.mark.asyncio
async def test_max_callback_records_label(monkeypatch):
    class Max:
        async def answer_callback(self, *args, **kwargs):
            return True

        async def send_message(self, *args, **kwargs):
            return True

    async def reply(*args, **kwargs):
        return "Стоимость обучения"

    monkeypatch.setattr(main, "handle_message", reply)
    await main._process_update({
        "type": "message_callback", "callback": {
            "callback_id": "callback-2", "payload": "menu:price", "sender": {"user_id": "u1"},
        },
    }, "message_callback", Max())
    conv = crm_store.find_conversation("max", "u1")
    assert crm_store.get_messages(conv["id"])[0]["text"] == "Стоимость обучения"
