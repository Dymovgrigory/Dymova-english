import pytest

from app import crm_ingest, crm_store, lead_manager, registration
from app.config import settings
from app.knowledge.kb import get_kb
from app.memory import Conversation, Lead, STAGE_DONE, STAGE_LEAD


class UnavailableBigBen:
    async def create_lead(self, *args, **kwargs):
        return False


class UnavailableMax:
    async def send_message(self, *args, **kwargs):
        return False


@pytest.fixture
def conversation(monkeypatch):
    monkeypatch.setattr(settings, "ADMIN_MAX_IDS", "")
    return Conversation(
        user_id="test-chat-lead",
        stage=STAGE_LEAD,
        lead_step="confirm",
        lead=Lead(fio_parent="Анна", fio_child="Миша", phone="+79000000000", age="9", branch="Онлайн"),
    )


@pytest.mark.asyncio
async def test_confirmed_chat_lead_survives_bigben_outage(conversation):
    uid = conversation.user_id
    customer_id = crm_store.upsert_customer_for_identity("max", uid)
    crm_store.get_or_create_conversation(customer_id, "max", uid)
    handoff_id = crm_ingest.ingest_handoff("max", uid, "Запрос сотрудника")

    reply, submitted = await lead_manager.step(
        conversation, "да", get_kb(), UnavailableBigBen(), UnavailableMax(),
    )

    assert submitted and conversation.stage == STAGE_DONE
    assert "приняли" in reply
    lead, = crm_store.list_callback_requests(kind="lead")
    assert lead["contact"]["phone"] == "+79000000000"
    assert crm_store.get_callback_request(handoff_id)["reason"] == "Запрос сотрудника"
    assert crm_ingest.ingest_handoff("max", uid, "Уточнение для сотрудника") == handoff_id
    assert crm_store.get_callback_request(lead["id"])["reason"] == "Онлайн"


@pytest.mark.asyncio
async def test_chat_lead_keeps_confirmation_when_all_channels_fail(conversation, monkeypatch):
    monkeypatch.setattr(crm_ingest, "ingest_dialog_lead", lambda *_: None)

    reply, submitted = await lead_manager.step(
        conversation, "да", get_kb(), UnavailableBigBen(), UnavailableMax(),
    )

    assert not submitted
    assert "не удалось" in reply
    assert conversation.lead_step == "confirm"
    assert conversation.stage == STAGE_LEAD
    assert not conversation.lead_submitted


@pytest.mark.asyncio
async def test_registration_visible_in_admin_when_bigben_unavailable(conversation):
    await registration._submit_registration(conversation, UnavailableBigBen())

    lead, = crm_store.list_callback_requests(kind="lead")
    assert lead["contact"]["fio_parent"] == "Анна"
    assert lead["contact"]["age"] == "9"
