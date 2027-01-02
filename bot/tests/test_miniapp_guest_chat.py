from fastapi.testclient import TestClient

from app import crm_store, main, memory
from app.config import settings


def test_guest_chat_keeps_messages_in_one_conversation(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", str(tmp_path / "guest.db"))
    monkeypatch.setattr(settings, "STATE_FILE", "")
    monkeypatch.setattr(settings, "MINIAPP_AUTH_REQUIRED", True)
    memory._store = None
    crm_store.reset()

    async def reply(user_id, text, platform):
        assert platform == "web"
        return f"Ответ на {text}"

    monkeypatch.setattr(main, "handle_message", reply)
    try:
        client = TestClient(main.app)
        first = client.post("/api/miniapp/chat", json={"text": "Цена", "user_id": "tg:123"})
        assert first.status_code == 200
        session_id = first.json()["guest_session_id"]
        second = client.post("/api/miniapp/chat", json={"text": "Расписание", "guest_session_id": session_id})
        assert second.json()["guest_session_id"] == session_id
        assert not second.json()["awaiting_manager"]
        conv = crm_store.find_conversation("web", f"web:{session_id}")
        assert conv is not None
        assert [m["text"] for m in crm_store.get_messages(conv["id"], limit=10)] == [
            "Цена", "Ответ на Цена", "Расписание", "Ответ на Расписание",
        ]
        assert crm_store.find_conversation("telegram", "tg:123") is None
    finally:
        memory._store = None
        crm_store.reset()
