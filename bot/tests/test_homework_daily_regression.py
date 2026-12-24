"""Regression checks for the daily homework probe and chat continuity."""
import asyncio
import importlib.util
from pathlib import Path
from unittest.mock import AsyncMock

import pytest
from app import homework, main, memory
from app.config import settings

TASK = "ДЗ: Объясни, как решать уравнения. 1. 3x + 7 = 22. 2. 4y - 3 = 25."
QUESTION = "Почему надо делать одно и то же с обеими частями?"
RULE = "Пункт 1: убери прибавленное число. Пункт 2: убери вычтенное число."
FOLLOWUP = "Это сохраняет равенство обеих частей уравнения."

@pytest.fixture
def chat(monkeypatch):
    store = memory.MemoryStore(":memory:")
    monkeypatch.setattr(main, "get_store", lambda: store)
    monkeypatch.setattr(settings, "GROUP_MODE_ENABLED", False)
    monkeypatch.setattr(settings, "IDENTIFICATION_REQUIRED", False)
    monkeypatch.setattr(settings, "REGISTRATION_REQUIRED", False)
    monkeypatch.setattr(main.crm_ingest, "ingest_inbound", lambda *a, **kw: None)
    monkeypatch.setattr(main.crm_ingest, "ingest_outbound", lambda *a, **kw: None)
    monkeypatch.setattr(main, "_link_button_rows", lambda *a: [])
    monkeypatch.setattr(main, "_contextual_buttons", lambda *a: [])
    general = AsyncMock(return_value="GENERAL")
    monkeypatch.setattr(main, "handle_message", general)
    client = AsyncMock()
    client.send_message.return_value = True
    yield client, store, general
    store._conn.close()

async def send(client, channel, text, message_id):
    if channel == "telegram":
        await main._process_telegram_update({"update_id":message_id,"message":{
            "message_id":message_id,"chat":{"id":99001,"type":"private"},
            "from":{"id":99001,"first_name":"Synthetic"},"text":text}},client)
    else:
        await main._process_update({"message":{"sender":{"user_id":"99001"},
            "recipient":{"chat_type":"dialog"},"body":{"text":text}}},"message_created",client)
    return client.send_message.await_args.args[1]

@pytest.mark.asyncio
@pytest.mark.parametrize("channel",["max","telegram"])
async def test_followup_uses_original_task_and_previous_hint(chat, monkeypatch, channel):
    client,store,general=chat
    monkeypatch.setattr(main,"explain_homework_text",AsyncMock(return_value=RULE))
    follow=AsyncMock(return_value=FOLLOWUP)
    monkeypatch.setattr(main,"explain_homework_followup",follow,raising=False)
    assert await send(client,channel,TASK,1)==RULE
    assert await send(client,channel,QUESTION,2)==FOLLOWUP
    call=follow.await_args.args
    assert "3x + 7 = 22" in call[0] and RULE==call[1] and QUESTION==call[2]
    general.assert_not_awaited()

@pytest.mark.asyncio
@pytest.mark.parametrize("channel",["max","telegram"])
async def test_after_homework_price_goes_to_consultant(chat,monkeypatch,channel):
    client,store,general=chat
    monkeypatch.setattr(main,"explain_homework_text",AsyncMock(return_value=RULE))
    follow=AsyncMock(return_value=FOLLOWUP)
    monkeypatch.setattr(main,"explain_homework_followup",follow,raising=False)
    await send(client,channel,TASK,1)
    assert await send(client,channel,"Сколько стоит обучение в вашей школе?",2)=="GENERAL"
    follow.assert_not_awaited()

def test_prompt_requires_separate_hints_without_answers():
    for prompt in (homework._homework_system_prompt(),homework._homework_user_prompt("упражнение 3"),homework._homework_text_user_prompt(TASK)):
        assert "Пункт 1" in prompt and "Пункт 2" in prompt
        assert "не давай готов" in prompt.lower() or "без готовых ответов" in prompt.lower()

def test_context_expiration_and_state_roundtrip():
    from datetime import datetime, timedelta, timezone
    conv=memory.Conversation("99001")
    remember=getattr(memory,"set_active_homework_context",None)
    assert remember is not None
    remember(conv,TASK,RULE)
    assert memory.active_homework_context(conv)==(TASK,RULE)
    store=memory.MemoryStore(":memory:")
    try:
        store.save(conv)
        saved=store.get("99001")
        assert memory.active_homework_context(saved)==(TASK,RULE)
        saved.active_homework_at=(datetime.now(timezone.utc)-timedelta(minutes=11)).isoformat()
        assert memory.active_homework_context(saved) is None
    finally:
        store._conn.close()

@pytest.fixture
def probe():
    path=Path(__file__).resolve().parents[2]/"deploy/timeweb/monitor/runtime_probe.py"
    spec=importlib.util.spec_from_file_location("runtime_homework_probe",path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def test_probe_accepts_valid_hint_and_rejects_fallback(probe,monkeypatch):
    monkeypatch.delattr(homework,"HOMEWORK_HINT_FALLBACK",raising=False)
    assert probe.issue_with_reply(RULE,r"never")==""
    assert probe.issue_with_reply(homework.HOMEWORK_TEXT_FALLBACK,r"never")
    assert probe.issue_with_reply("Пункт 1: подсказка",r"never")
    assert probe.issue_with_reply(RULE+" x = 5",r"x\s*=\s*5")

@pytest.mark.asyncio
async def test_probe_uses_live_max_download_contract(probe):
    class FakeMain:
        async def _process_update(self, update, update_type, client):
            data,mime=await client.download_homework_image("https://example.invalid/task.png",8_000_000)
            assert data==b"synthetic" and mime=="image/jpeg"
            await client.send_message("synthetic",RULE)
    assert await probe.max_photo(FakeMain(),b"synthetic")==""
