"""Both channels must recover from a malformed but HTTP-200 model reply."""
import json as json_module
from unittest.mock import AsyncMock

import httpx
import pytest

from app import homework, llm, main, memory
from app.config import settings

RULE = "📘 Правило\nГлагол to be меняется по лицам."
TASK = "Вставь am/is/are: I __ nine."
MALFORMED = [
    None, [], {"choices": [None]}, {"choices": {}},
    {"choices": [{"message": None}]}, {"choices": [{"message": []}]},
    {"choices": [{"message": {"content": ["unexpected"]}}]},
    {"choices": [{"message": {"content": {"text": "unexpected"}}}]},
]

class FakeHTTP:
    def __init__(self, answers):
        self.answers = iter(answers)
        self.calls = []
    async def post(self, url, headers=None, json=None, timeout=None):
        self.calls.append((url, json))
        try:
            body = next(self.answers)
        except StopIteration:
            pytest.fail("unexpected additional request")
        return httpx.Response(200, content=json_module.dumps(body).encode(),
                              request=httpx.Request("POST", url))

@pytest.fixture
def fake_provider(monkeypatch):
    monkeypatch.setattr(settings, "LLM_API_KEY", "synthetic-primary")
    monkeypatch.setattr(settings, "LLM_BASE_URL", "https://primary.example/v1")
    monkeypatch.setattr(settings, "LLM_MODEL", "primary-model")
    monkeypatch.setattr(settings, "LLM_ROLE_REASONING", "reasoning-model")
    monkeypatch.setattr(settings, "LLM_ROLE_VISION", "vision-model")
    monkeypatch.setattr(settings, "LLM_FALLBACKS", json_module.dumps([{
        "base_url": "https://reserve.example/v1", "api_key": "synthetic-reserve",
        "model": "reserve-model"
    }]))
    def setup(answers):
        client = FakeHTTP(answers)
        monkeypatch.setattr(llm, "_client", client)
        return client
    return setup

def response(text):
    return {"choices": [{"message": {"content": text}}]}

@pytest.mark.asyncio
@pytest.mark.parametrize("bad", MALFORMED)
@pytest.mark.parametrize("photo", [False, True], ids=["text", "photo"])
async def test_homework_malformed_primary_uses_reserve(fake_provider, bad, photo):
    client = fake_provider([bad, response(RULE)])
    if photo:
        reply = await homework.explain_homework_image(b"synthetic PNG", "image/png")
    else:
        reply = await homework.explain_homework_text(TASK)
    assert reply and reply.startswith("📘 Правило")
    assert [x[0] for x in client.calls] == [
        "https://primary.example/v1/chat/completions",
        "https://reserve.example/v1/chat/completions",
    ]
    assert client.calls[0][1]["model"] == ("vision-model" if photo else "reasoning-model")
    assert client.calls[1][1]["model"] == "reserve-model"
    assert llm.get_llm().fallback_switches == 1

@pytest.mark.asyncio
@pytest.mark.parametrize("photo", [False, True], ids=["text", "photo"])
async def test_homework_all_malformed_is_clean_failure(fake_provider, photo):
    client = fake_provider([{"choices":[{"message":None}]}, {"choices":[None]}])
    reply = await (homework.explain_homework_image(b"synthetic", "image/png")
                   if photo else homework.explain_homework_text(TASK))
    assert reply is None
    assert len(client.calls) == 2

@pytest.fixture
def max_scenario(monkeypatch):
    store = memory.MemoryStore(":memory:")
    monkeypatch.setattr(main, "get_store", lambda: store)
    monkeypatch.setattr(settings, "GROUP_MODE_ENABLED", False)
    monkeypatch.setattr(main.crm_ingest, "ingest_inbound", lambda *a, **kw: None)
    monkeypatch.setattr(main.crm_ingest, "ingest_outbound", lambda *a, **kw: None)
    monkeypatch.setattr(main, "_link_button_rows", lambda *a: [])
    general = AsyncMock(return_value="GENERAL")
    monkeypatch.setattr(main, "handle_message", general)
    class FakeMAX:
        def __init__(self): self.sent = []
        async def send_message(self, user_id, text, buttons=None):
            self.sent.append(text)
            return True
        async def download_homework_image(self, url, limit):
            return b"synthetic PNG", "image/png"
    yield FakeMAX(), store, general
    store._conn.close()

async def max_send(fake, text):
    await main._process_update({"message": {"sender":{"user_id":"99001"},
         "recipient":{"chat_type":"dialog"}, "body":{"text":text}}}, "message_created", fake)

@pytest.mark.asyncio
@pytest.mark.parametrize("failure", [None, AttributeError("synthetic")])
async def test_max_text_retry_stays_in_homework(max_scenario, monkeypatch, failure):
    fake,store,general=max_scenario
    tutor=AsyncMock(side_effect=[failure, RULE])
    monkeypatch.setattr(main, "explain_homework_text", tutor)
    await max_send(fake, "Помоги с домашкой")
    assert store.get("99001").awaiting_homework
    await max_send(fake, TASK)
    assert fake.sent[-1] == homework.HOMEWORK_TEXT_FALLBACK
    assert store.get("99001").awaiting_homework
    await max_send(fake, "They __ happy")
    assert fake.sent[-1] == RULE
    assert not store.get("99001").awaiting_homework
    assert tutor.await_count == 2
    general.assert_not_awaited()

@pytest.mark.asyncio
async def test_max_photo_adapter_recovers_from_malformed_provider(fake_provider, max_scenario):
    fake,store,general=max_scenario
    client=fake_provider([{"choices":[{"message":None}]}, response(RULE)])
    await main._process_update({"message":{"sender":{"user_id":"99001"},
        "recipient":{"chat_type":"dialog"},"body":{"text":"",
          "attachments":[{"type":"image","payload":{"url":"https://i.oneme.ru/i?synthetic"}}]}}},
        "message_created",fake)
    assert fake.sent[-1].startswith("📘 Правило")
    assert len(client.calls)==2
    assert client.calls[0][1]["model"]=="vision-model"
    assert not store.get("99001").awaiting_homework
    general.assert_not_awaited()

@pytest.mark.asyncio
async def test_telegram_text_adapter_recovers_from_malformed_provider(fake_provider, max_scenario,monkeypatch):
    fake,store,general=max_scenario
    client=fake_provider([{"choices":[{"message":None}]},response(RULE)])
    monkeypatch.setattr(main,"_contextual_buttons",lambda *a:[])
    await main._process_telegram_update({"update_id":9901,
        "message":{"message_id":9901,"chat":{"id":99001},
        "text":"Помоги с домашкой: "+TASK}},fake)
    assert fake.sent[-1].startswith("📘 Правило")
    assert len(client.calls)==2
    assert client.calls[0][1]["model"]=="reasoning-model"
    assert not store.get("tg:99001",platform=main.TELEGRAM_PLATFORM).awaiting_homework
    general.assert_not_awaited()
