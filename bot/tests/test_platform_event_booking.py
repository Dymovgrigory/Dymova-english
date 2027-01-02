from types import SimpleNamespace

import pytest

from app.platform import bb_store, booking, public_api
from tests.test_platform_api import _seed, client  # noqa: F401


@pytest.mark.parametrize("caption", ["Киновечеринка", "Кино-вечеринки", "Музлото", "МК по английскому", "Мастер-класс", "Пижамная вечеринка"])
def test_activity_formats_are_events_even_without_crm_flag(caption):
    assert booking.is_event_group({"caption": caption}, {"for_events": False})


def test_individuals_hidden_using_group_metadata(client):
    _seed()
    bb_store.upsert_group_meta(1, title="Индивидуальные занятия")
    assert client.get("/api/platform/groups").json()["data"] == []
    assert client.get("/api/platform/schedule").json()["data"] == []


def test_named_event_without_metadata_is_separate_and_cannot_be_trial(client):
    _seed()
    bb_store.upsert_group({"id": 1, "caption": "Квест Знакомство со школой",
                           "capacity": 10, "occupied": 1, "free_slots": 9,
                           "filial": {"id": 10, "caption": "Филиал"}, "schedule": []})
    card = client.get("/api/platform/groups").json()["data"][0]
    assert card["is_event"] and not card["event_payment_available"]
    response = client.post("/api/platform/booking", json={
        "parent_name": "Анна", "phone": "+79265552671", "group_id": 1, "lesson_id": 55,
    })
    assert response.status_code == 400


def test_event_request_is_saved_once_without_payment(client, monkeypatch):
    _seed()
    bb_store.upsert_group_meta(1, for_events=True, cost_per_event=1200)
    notified = []

    async def notify(text):
        notified.append(text)

    monkeypatch.setattr(public_api, "_notify_staff", notify)
    data = dict(parent_name="Анна", phone="+79265552671", group_id=1, lesson_id=55,
                kind="event_request", idempotency_key="test-event-1")
    first = client.post("/api/platform/booking", json=data)
    second = client.post("/api/platform/booking", json=data)
    assert first.status_code == second.status_code == 201
    assert first.json()["status"] == "request_received"
    assert first.json()["request_id"] == second.json()["request_id"]
    assert len(notified) == 1


def test_event_cannot_be_booked_as_trial_or_for_another_lesson(client):
    _seed()
    bb_store.upsert_group_meta(1, for_events=True, cost_per_event=1200)
    data = dict(parent_name="Анна", phone="+79265552671", group_id=1, lesson_id=55)
    assert client.post("/api/platform/booking", json=data).status_code == 400
    data.update(kind="event_request", lesson_id=999)
    assert client.post("/api/platform/booking", json=data).status_code == 400


def test_payment_disabled_without_config(client, monkeypatch):
    _seed()
    bb_store.upsert_group_meta(1, for_events=True, cost_per_event=1200)
    monkeypatch.setattr(public_api.billing, "get_provider", lambda: SimpleNamespace(configured=False))
    card = client.get("/api/platform/groups").json()["data"][0]
    assert card["is_event"] and not card["event_payment_available"]
    response = client.post("/api/platform/booking", json=dict(
        parent_name="Анна", phone="+79265552671", group_id=1, lesson_id=55, kind="event"))
    assert response.status_code == 503


def test_event_payment_uses_event_price_and_provider(client, monkeypatch):
    _seed()
    bb_store.upsert_group_meta(1, for_events=True, cost_per_event=1200)
    monkeypatch.setattr(public_api.billing, "get_provider", lambda: SimpleNamespace(configured=True))
    monkeypatch.setattr(public_api, "get_bigben_v2", lambda: SimpleNamespace(configured=True))
    calls = []

    async def paid(req):
        from fastapi.responses import JSONResponse
        calls.append(req.kind)
        return JSONResponse({"status": "awaiting_payment"}, status_code=201)

    monkeypatch.setattr(public_api, "_create_paid_booking", paid)
    response = client.post("/api/platform/booking", json=dict(
        parent_name="Анна", phone="+79265552671", group_id=1, lesson_id=55, kind="event"))
    assert response.status_code == 201
    assert response.json()["status"] == "awaiting_payment" and calls == ["event"]


async def test_event_without_student_never_creates_demo_lesson(client, monkeypatch):
    _seed()
    bb_store.upsert_group_meta(1, for_events=True, cost_per_event=1200)
    monkeypatch.setattr(booking.settings, "BIGBEN_INTERNAL_TOKEN", "")

    class FakeBigBen:
        async def create_lead(self, **kwargs):
            assert "мероприятие" in kwargs["comment"]
            return {"id": 77}

    monkeypatch.setattr(booking, "get_bigben_v2", lambda: FakeBigBen())
    booking_id, _ = bb_store.create_booking(
        parent_name="Анна", phone="+79265552671", child_name="", child_age="", comment="",
        source="test", group_id=1, lesson_id=55, filial_id=10, idempotency_key="event-fulfill", kind="event")
    result = await booking.fulfill_trial(booking_id, idem="event-fulfill", fresh=bb_store.get_group(1))
    assert result.status == "needs_confirmation" and result.lead_id == 77
    row = bb_store.booking_by_id(booking_id)
    assert row["demo_lesson_id"] is None and row["status"] == "needs_confirmation"
    repeated = await booking.fulfill_trial(booking_id, idem="event-fulfill", fresh=bb_store.get_group(1))
    assert repeated.status == "needs_confirmation"
