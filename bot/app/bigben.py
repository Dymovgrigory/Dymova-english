"""Клиент интеграции с BigBen CRM («интеграция с сайтом через API»).

Заявки отправляются GET-запросом с обязательными полями key, pipeline_id,
pipeline_status_id и данными лида (fio, fio_parent, birthday, phone, source,
user_note и др.). Документация:
https://bigbencrm.sitehelp.me/upravlenie_shkoloy/integratsii/integratsiya_s_saytom_cherez_api.html
"""
from __future__ import annotations

import asyncio
import logging

import httpx

from app.config import settings
from app.memory import Lead

logger = logging.getLogger(__name__)


class BigBenClient:
    @property
    def configured(self) -> bool:
        return bool(
            settings.BIGBEN_API_URL
            and settings.BIGBEN_API_KEY
            and settings.BIGBEN_PIPELINE_ID
            and settings.BIGBEN_PIPELINE_STATUS_ID
        )

    async def create_lead(
        self, lead: Lead, source: str, note: str = "", utm: dict | None = None
    ) -> bool:
        if not self.configured:
            return await self._create_lead_via_public_api(lead, source, note, utm)

        params = {
            "key": settings.BIGBEN_API_KEY,
            "pipeline_id": settings.BIGBEN_PIPELINE_ID,
            "pipeline_status_id": settings.BIGBEN_PIPELINE_STATUS_ID,
            "source": source[:255],
        }
        if lead.fio_child:
            params["fio"] = lead.fio_child[:255]
        if lead.fio_parent:
            params["fio_parent"] = lead.fio_parent[:255]
        if lead.phone:
            params["phone"] = lead.phone[:20]
        if lead.birthday:
            params["birthday"] = lead.birthday
        if lead.comment:
            params["phone_comment"] = lead.comment[:255]

        user_note = note or _build_note(lead)
        utm_note = _format_utm(utm)
        if utm_note:
            user_note = f"{user_note}. {utm_note}" if user_note else utm_note
        if user_note:
            params["user_note"] = user_note[:1000]

        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(settings.BIGBEN_API_URL, params=params)
            if resp.status_code == 200:
                logger.info("BigBen lead создан: %s", lead.fio_parent)
                return True
            logger.error("BigBen ошибка: status=%s body=%s", resp.status_code, resp.text[:300])
            return False
        except Exception:
            logger.exception("BigBen запрос не удался")
            return False


    async def _create_lead_via_public_api(
        self, lead: Lead, source: str, note: str, utm: dict | None
    ) -> bool:
        from app.platform.bigben_v2 import BigBenError, get_bigben_v2

        client = get_bigben_v2()
        phone = lead.phone.strip()
        if not client.configured or not phone:
            logger.warning("BigBen: для отправки заявки нужен доступ к API и номер")
            return False

        details = []
        if lead.fio_child and lead.fio_parent:
            details.append(f"Ребёнок: {lead.fio_child}")
        details.extend(filter(None, (note or _build_note(lead), lead.comment, _format_utm(utm))))
        try:
            await asyncio.wait_for(
                client.create_lead(
                    name=(lead.fio_parent.strip() or lead.fio_child.strip() or "Заявка")[:255],
                    phone=phone,
                    source=source[:255],
                    comment=". ".join(details)[:800],
                ),
                timeout=5,
            )
        except TimeoutError:
            logger.warning("BigBen: истекло время ожидания при отправке заявки")
            return False
        except BigBenError as exc:
            logger.warning("BigBen: заявка не принята, status=%s code=%s", exc.status, exc.code)
            return False
        return True


def _format_utm(utm: dict | None) -> str:
    if not utm:
        return ""
    parts = [f"{key}={value}" for key, value in sorted(utm.items()) if value not in ("", None)]
    return f"UTM: {', '.join(parts)}" if parts else ""


def _build_note(lead: Lead) -> str:
    parts = []
    if lead.course:
        parts.append(f"Курс: {lead.course}")
    if lead.branch:
        parts.append(f"Филиал: {lead.branch}")
    if lead.age:
        parts.append(f"Возраст ребёнка: {lead.age}")
    parts.append("Заявка из MAX-бота Фоксинбург")
    return ". ".join(parts)


_client: BigBenClient | None = None


def get_bigben() -> BigBenClient:
    global _client
    if _client is None:
        _client = BigBenClient()
    return _client
