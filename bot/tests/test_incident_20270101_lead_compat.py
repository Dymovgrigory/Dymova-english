"""Regression for stored Lead fields from another release (MAX/TG, Jan 1)."""
import json
from unittest.mock import AsyncMock

import pytest

from app import main, memory
from app.config import settings


def _insert_saved(store, platform, user_id, lead):
    payload = {
        "platform": platform,
        "user_id": user_id,
        "lead": lead,
        "history": [{"role": "user", "content": "Earlier synthetic message"}],
        "selected_course": "Английский",
        "student_id": 0,
        "registered": False,
    }
    store._conn.execute(
        "INSERT INTO conversations(platform,user_id,payload) VALUES (?,?,?)",
        (platform, user_id, json.dumps(payload)),
    )


def _read_payload(store, platform, user_id):
    row = store._conn.execute(
        "SELECT payload FROM conversations WHERE platform=? AND user_id=?",
        (platform, user_id),
    ).fetchone()
    return json.loads(row["payload"])


@pytest.mark.parametrize("platform,user_id", [("max", "test-max"), ("telegram", "tg:test-tg")])
@pytest.mark.parametrize("flag", [True, False, None])
def test_legacy_phone_field_round_trip(tmp_path, platform, user_id, flag):
    path = tmp_path / "state.db"
    store = memory.MemoryStore(path)
    _insert_saved(store, platform, user_id, {
        "fio_parent": "Synthetic parent",
        "phone": "+70000000000",
        "phone_confirmed": flag,
        "future_field": {"nested": ["untouched", False, 0]},
    })
    conv = store.get(user_id, platform=platform)
    assert conv.lead.phone == "+70000000000"
    assert conv.student_id == 0 and not conv.registered
    assert conv.selected_course == "Английский"
    assert conv.history[0]["content"] == "Earlier synthetic message"
    conv.lead.comment = "Updated in current release"
    store.save(conv)
    store._conn.close()

    # Reopen actual SQLite file; unknown persisted keys must remain intact.
    reopened = memory.MemoryStore(path)
    try:
        payload = _read_payload(reopened, platform, user_id)
        assert payload["lead"]["phone_confirmed"] is flag
        assert payload["lead"]["future_field"] == {"nested": ["untouched", False, 0]}
        assert payload["lead"]["comment"] == "Updated in current release"
        assert len(reopened.all_conversations()) == 1
        assert reopened.get(user_id, platform=platform).lead.phone == "+70000000000"
    finally:
        reopened._conn.close()


def test_new_and_old_records_without_field_dont_acquire_it(tmp_path):
    store = memory.MemoryStore(tmp_path / "state.db")
    try:
        _insert_saved(store, "max", "old", {"phone": "+70000000000"})
        for uid in ("old", "new"):
            conv = store.get(uid, platform="max")
            store.save(conv)
            assert set(_read_payload(store, "max", uid)["lead"]) == {
                "fio_parent", "phone", "fio_child", "birthday", "age", "course",
                "branch", "comment", "email", "city",
            }
    finally:
        store._conn.close()


@pytest.fixture
def harness(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", str(tmp_path / "bot.db"))
    monkeypatch.setattr(settings, "STATE_FILE", "")
    monkeypatch.setattr(settings, "CONV_LOG_FILE", str(tmp_path / "log.jsonl"))
    monkeypatch.setattr(memory, "_store", None)
    monkeypatch.setattr(settings, "LLM_API_KEY", "")
    monkeypatch.setattr(settings, "LLM_FALLBACKS", "[]")
    monkeypatch.setattr(settings, "IDENTIFICATION_REQUIRED", False)
    monkeypatch.setattr(settings, "REGISTRATION_REQUIRED", False)
    return memory.get_store()


@pytest.mark.asyncio
async def test_existing_dialogs_reply_through_both_real_ingress_paths(harness):
    ids = [("max", "99123401", True), ("telegram", "tg:99123402", False)]
    for platform, uid, flag in ids:
        _insert_saved(harness, platform, uid, {"phone_confirmed": flag})
    max_client, telegram = AsyncMock(), AsyncMock()
    max_client.send_message.return_value = telegram.send_message.return_value = True
    await main._process_update_safe(
        {"message": {"sender": {"user_id": 99123401}, "body": {"text": "Привет"}}},
        "message_created",
        max_client,
    )
    await main._process_telegram_update(
        {"update_id": 99123402, "message": {"message_id": 1,
         "chat": {"id": 99123402, "type": "private"},
         "from": {"id": 99123402}, "text": "Привет"}},
        telegram,
    )
    replies = [max_client.send_message.await_args.args[1], telegram.send_message.await_args.args[1]]
    assert all("Здравствуйте" in reply for reply in replies), replies
    for platform, uid, flag in ids:
        conv = harness.get(uid, platform=platform)
        assert any(m["role"] == "assistant" for m in conv.history)
        assert conv.student_id == 0 and not conv.registered
        assert _read_payload(harness, platform, uid)["lead"]["phone_confirmed"] is flag
