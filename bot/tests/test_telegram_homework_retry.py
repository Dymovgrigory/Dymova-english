"""Telegram homework: real handler, isolated conversation, no external requests."""
from unittest.mock import AsyncMock, patch

import pytest

from app import homework, main
from app.memory import MemoryStore

CHAT_ID = 4567001
INVITATION = "Помоги с домашкой"
TASK = "Вставь was/were: We __ happy."
RETRY = "Вставь was/were: They __ happy."
DIRECT = "Помоги с домашкой: вставь am/is/are — I __ nine."
RULE = "📘 Правило\nТренируем глагол to be на похожем примере."


class FakeTelegram:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat_id, text, buttons=None):
        self.sent.append(text)
        return True


@pytest.fixture
def scenario(monkeypatch):
    store = MemoryStore(":memory:")
    monkeypatch.setattr(main, "get_store", lambda: store)
    monkeypatch.setattr(main.crm_ingest, "ingest_inbound", lambda *args, **kwargs: None)
    monkeypatch.setattr(main.crm_ingest, "ingest_outbound", lambda *args, **kwargs: None)
    monkeypatch.setattr(main, "_contextual_buttons", lambda *args: [])
    general = AsyncMock(return_value="GENERAL")
    monkeypatch.setattr(main, "handle_message", general)
    try:
        yield FakeTelegram(), store, general
    finally:
        store._conn.close()


async def send(telegram, index, text):
    await main._process_telegram_update({
        "update_id": index,
        "message": {"message_id": index, "chat": {"id": CHAT_ID}, "text": text},
    }, telegram)


def awaiting(store):
    return store.get(f"tg:{CHAT_ID}", platform=main.TELEGRAM_PLATFORM).awaiting_homework


@pytest.mark.asyncio
async def test_direct_and_invitation_text_reach_reasoning_gateway(scenario, monkeypatch):
    telegram, store, general = scenario
    gateway = AsyncMock()
    gateway.complete.return_value = RULE
    monkeypatch.setattr(homework, "get_gateway", lambda: gateway)

    await send(telegram, 1, DIRECT)
    assert telegram.sent[-1].startswith("📘")
    assert not awaiting(store)
    await send(telegram, 2, INVITATION)
    assert telegram.sent[-1] == homework.HOMEWORK_INVITE
    assert awaiting(store)
    await send(telegram, 3, TASK)
    assert telegram.sent[-1].startswith("📘")
    assert not awaiting(store)
    assert gateway.complete.await_count == 2
    assert all(call.args[0] == homework.ROLE_REASONING for call in gateway.complete.await_args_list)
    assert "was/were" in gateway.complete.await_args.args[1][1]["content"]
    general.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", [None, AttributeError("synthetic gateway failure")])
async def test_tutor_failure_rearms_retry_and_returns_specific_fallback(scenario, monkeypatch, failure):
    telegram, store, general = scenario
    gateway = AsyncMock()
    gateway.complete.side_effect = [failure, RULE]
    monkeypatch.setattr(homework, "get_gateway", lambda: gateway)

    await send(telegram, 1, INVITATION)
    await send(telegram, 2, TASK)
    assert telegram.sent[-1] == homework.HOMEWORK_TEXT_FALLBACK
    assert awaiting(store), "бот просит переформулировать: следующий текст должен вновь идти тьютору"
    await send(telegram, 3, RETRY)
    assert telegram.sent[-1].startswith("📘")
    assert not awaiting(store)
    assert gateway.complete.await_count == 2
    general.assert_not_awaited()


@pytest.mark.asyncio
async def test_direct_task_failure_also_rearms_retry(scenario, monkeypatch):
    telegram, store, general = scenario
    gateway = AsyncMock()
    gateway.complete.side_effect = [None, RULE]
    monkeypatch.setattr(homework, "get_gateway", lambda: gateway)

    await send(telegram, 1, DIRECT)
    assert telegram.sent[-1] == homework.HOMEWORK_TEXT_FALLBACK
    assert awaiting(store)
    await send(telegram, 2, RETRY)
    assert telegram.sent[-1].startswith("📘")
    assert not awaiting(store)
    assert gateway.complete.await_count == 2
    general.assert_not_awaited()
