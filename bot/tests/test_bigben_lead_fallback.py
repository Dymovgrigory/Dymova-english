import pytest

from app.bigben import BigBenClient
from app.config import settings
from app.memory import Lead
from app.platform import bigben_v2


@pytest.mark.asyncio
@pytest.mark.parametrize("allowed", [True, False])
async def test_lead_uses_public_api_without_site_key(monkeypatch, allowed):
    calls = []

    class PublicAPI:
        configured = True

        async def create_lead(self, **fields):
            calls.append(fields)
            if not allowed:
                raise bigben_v2.BigBenError("Нет права записи", status=403, code="insufficient_scope")
            return {"id": 1}

    monkeypatch.setattr(settings, "BIGBEN_API_KEY", "")
    monkeypatch.setattr(bigben_v2, "get_bigben_v2", PublicAPI)

    lead = Lead(fio_parent="Демо", fio_child="Ученик", phone="+79990000001")
    assert await BigBenClient().create_lead(lead, source="Сайт") is allowed
    assert len(calls) == 1
    assert calls[0]["phone"] == lead.phone
    assert "Ребёнок: Ученик" in calls[0]["comment"]
