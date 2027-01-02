from httpx import ASGITransport, AsyncClient
from unittest.mock import AsyncMock, Mock
import itertools
import pytest
from app import main

@pytest.mark.asyncio
@pytest.mark.parametrize("saved,crm,max_ok,email", itertools.product((False, True), repeat=4))
async def test_site_ack(monkeypatch, saved, crm, max_ok, email):
    monkeypatch.setattr(main, "_lead_rate_limited", lambda _: False)
    monkeypatch.setattr(main.crm_ingest, "ingest_lead_request", Mock(return_value="synthetic-internal-id" if saved else None))
    monkeypatch.setattr(main, "_send_form_lead_to_bigben", AsyncMock(return_value=crm))
    monkeypatch.setattr(main, "_notify_form_lead_admins", AsyncMock(return_value=max_ok))
    monkeypatch.setattr(main, "send_lead_email", Mock(return_value=email))
    monkeypatch.setattr(main, "_admin_base_url", lambda: "")
    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://fixture.invalid") as client:
        response = await client.post("/api/lead",json={"fio_parent":"Fixture","phone":"+70000000000"})
    assert response.status_code==200
    result=response.json()
    assert result == {"ok":saved or crm or max_ok or email, "request_saved":saved, "crm_accepted":crm, "max_notified":max_ok, "email_notified":email}
