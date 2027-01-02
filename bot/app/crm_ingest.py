"""Ingestion-слой: запись всех сообщений всех каналов в CRM-хранилище.

Тонкая прослойка между обработчиками (MAX webhook, Telegram polling,
веб-виджет) и crm_store. Главное правило: сбой CRM-записи НИКОГДА не должен
ломать ответ клиенту, поэтому каждая функция глушит и логирует исключения.
"""
from __future__ import annotations

import logging

from app.memory import Conversation

from app import crm_store

logger = logging.getLogger(__name__)


def _channel_for_user(user_id: str) -> str:
    """Канал по префиксу user_id: tg:... — telegram, web:... — виджет, иначе MAX."""
    if user_id.startswith("tg:"):
        return "telegram"
    if user_id.startswith("web:"):
        return "web"
    return "max"


def ingest_inbound(
    channel: str,
    external_user_id: str,
    text: str,
    external_event_id: str | None = None,
    external_message_id: str | None = None,
    name: str = "",
    first_name: str = "",
    last_name: str = "",
    username: str = "",
    phone: str = "",
) -> dict | None:
    """Входящее сообщение: событие, клиент, диалог, сообщение.

    Возвращает контекст для ingest_outbound или None (дубликат события или
    сбой записи — в обоих случаях исходящее логировать не привязываясь).
    """
    try:
        event_id = None
        if external_event_id:
            event_id, is_dup = crm_store.record_inbound_event(
                channel, str(external_event_id),
                {"user": external_user_id, "text": (text or "")[:500]},
            )
            if is_dup:
                # Дедуп выше по стеку (processed_events) обычно отсекает ретрай
                # раньше, но если событие всё же дошло повторно — не плодим
                # дубли сообщений.
                logger.info("crm: дубликат события %s/%s", channel, external_event_id)
                return None
        customer_id = crm_store.upsert_customer_for_identity(
            channel, external_user_id,
            name=name, first_name=first_name, last_name=last_name,
            username=username, phone=phone,
        )
        conversation_id = crm_store.get_or_create_conversation(customer_id, channel, external_user_id)
        message_id, _ = crm_store.add_message(
            conversation_id, customer_id, channel, "in", "customer", text,
            external_message_id=external_message_id,
        )
        return {
            "event_id": event_id,
            "customer_id": customer_id,
            "conversation_id": conversation_id,
            "message_id": message_id,
            "channel": channel,
        }
    except Exception:
        logger.exception("crm: ошибка записи входящего %s/%s", channel, external_user_id)
        return None


def ingest_activity(channel: str, external_user_id: str, action: str,
                    section: str = "", external_event_id: str | None = None,
                    name: str = "") -> dict | None:
    """Записывает нажатие в историю без отправки сообщения клиенту."""
    try:
        event_id = None
        if external_event_id:
            event_id, duplicate = crm_store.record_inbound_event(
                channel, external_event_id, {"action": action, "section": section},
            )
            if duplicate:
                return None
        customer_id = crm_store.upsert_customer_for_identity(channel, external_user_id, name=name)
        conversation_id = crm_store.get_or_create_conversation(customer_id, channel, external_user_id)
        message_id, _ = crm_store.add_message(
            conversation_id, customer_id, channel, "activity", "customer_activity", action,
            payload={"section": section},
        )
        if event_id:
            crm_store.mark_event_processed(event_id)
        return {"event_id": event_id, "customer_id": customer_id,
                "conversation_id": conversation_id, "message_id": message_id, "channel": channel}
    except Exception:
        logger.exception("crm: ошибка записи действия клиента")
        return None


def ingest_outbound(
    ctx: dict | None,
    text: str,
    sender_type: str = "ai",
    ai_model: str | None = None,
    ok: bool = True,
    error: str | None = None,
) -> None:
    """Исходящее сообщение + закрытие события. Ошибки отправки фиксируем
    статусом failed, чтобы в админке было видно недоставленное."""
    if not ctx:
        return
    try:
        crm_store.add_message(
            ctx["conversation_id"], ctx["customer_id"], ctx["channel"],
            "out", sender_type, text,
            status="sent" if ok else "failed",
            error=None if ok else (error or "send failed"),
            ai_model=ai_model if sender_type == "ai" else None,
        )
        if ctx.get("event_id"):
            crm_store.mark_event_processed(
                ctx["event_id"],
                status="processed" if ok else "failed",
                error=None if ok else (error or "send failed"),
            )
    except Exception:
        logger.exception("crm: ошибка записи исходящего")


def ingest_ai_event(kind: str, platform: str, user_id: str, detail: dict | None = None) -> None:
    """Произвольное событие AI (error/fallback/tool_call...) с привязкой к диалогу."""
    try:
        channel = platform or _channel_for_user(user_id)
        conv = crm_store.find_conversation(channel, user_id)
        crm_store.add_ai_event(
            kind,
            conversation_id=conv["id"] if conv else None,
            customer_id=conv["customer_id"] if conv else None,
            detail=detail or {},
        )
    except Exception:
        logger.exception("crm: ошибка записи ai_event %s", kind)


def pop_pending_web(session_id: str) -> list[dict]:
    """Недоставленные ответы менеджера для виджета (сбой — пустой список)."""
    try:
        return crm_store.pop_pending_web_messages(session_id)
    except Exception:
        logger.exception("crm: ошибка выборки pending-сообщений")
        return []


def make_contact_snapshot(customer: dict | None, extra: dict | None = None) -> dict:
    """Снапшот контактов на момент заявки: имя, телефон, email, username и
    список каналов. extra (например, поля формы заявки) дополняет карточку."""
    snapshot: dict = {"name": "", "phone": "", "email": "", "username": "", "channels": []}
    if customer:
        snapshot.update({
            "name": customer.get("name") or "",
            "phone": customer.get("phone") or "",
            "email": customer.get("email") or "",
            "username": customer.get("username") or "",
            "channels": [i["channel"] for i in customer.get("identities") or []],
        })
    for key, value in (extra or {}).items():
        if value is not None:
            snapshot[key] = value
    return snapshot


def ingest_handoff(platform: str, user_id: str, reason: str = "") -> int | None:
    """Фиксирует передачу диалога администратору и создаёт заявку.

    Возвращает id заявки (или None при сбое записи — ответ клиенту сбой
    CRM никогда не ломает)."""
    try:
        channel = platform or _channel_for_user(user_id)
        conv = crm_store.find_conversation(channel, user_id)
        crm_store.add_ai_event(
            "handoff",
            conversation_id=conv["id"] if conv else None,
            customer_id=conv["customer_id"] if conv else None,
            detail={"reason": reason, "user_id": user_id},
        )
        if conv:
            # Режим менеджера — не навсегда: через MANAGER_AUTO_RESUME_MIN
            # минут тишины бот вернётся в диалог сам (см. ai_core).
            crm_store.set_ai_mode(
                conv["id"], "manager",
                paused_until=crm_store.auto_resume_until(),
                actor="bot",
            )
        customer = crm_store.get_customer(conv["customer_id"]) if conv else None
        return crm_store.create_callback_request(
            customer_id=conv["customer_id"] if conv else None,
            conversation_id=conv["id"] if conv else None,
            channel=channel,
            kind="admin_request",
            reason=reason,
            contact=make_contact_snapshot(customer),
            source=channel,
            last_message_id=crm_store.last_message_id(conv["id"]) if conv else None,
        )
    except Exception:
        logger.exception("crm: ошибка записи handoff")
        return None


def ingest_dialog_lead(conv: Conversation, source: str) -> int | None:
    """Сохраняет заявку из диалога в админке независимо от BigBen."""
    lead = conv.lead
    return ingest_lead_request(
        channel=conv.platform,
        external_user_id=conv.user_id,
        lead={
            "fio_parent": lead.fio_parent or conv.client_name,
            "fio_child": lead.fio_child,
            "phone": lead.phone,
            "birthday": lead.birthday,
            "age": lead.age,
            "course": lead.course,
            "branch": lead.branch,
            "comment": lead.comment,
        },
        source=source,
    )


def ingest_lead_request(
    channel: str,
    external_user_id: str = "",
    lead: dict | None = None,
    source: str = "",
    idempotency_key: str | None = None,
) -> int | crm_store.CallbackRequestReceipt | None:
    """Заявка из формы или чата как заявка в CRM.

    Клиент резолвится по идентичности канала, иначе — по телефону (склейка
    с уже известным клиентом), иначе заявка остаётся без привязки. reason —
    человекочитаемое резюме для списка заявок.
    """
    try:
        lead = lead or {}
        customer_id: int | None = None
        conversation_id: int | None = None
        if external_user_id:
            customer_id = crm_store.upsert_customer_for_identity(
                channel, external_user_id,
                name=str(lead.get("fio_parent") or ""),
                phone=str(lead.get("phone") or ""),
                child_name=str(lead.get("fio_child") or ""),
            )
            conversation_id = crm_store.get_or_create_conversation(
                customer_id, channel, external_user_id)
        elif lead.get("phone"):
            found = crm_store.find_customer_by_phone(str(lead["phone"]))
            if found:
                customer_id = int(found["id"])
        summary = ", ".join(
            part for part in (
                str(lead.get("course") or ""),
                str(lead.get("branch") or ""),
                str(lead.get("comment") or "")[:200],
            ) if part
        )
        contact = make_contact_snapshot(
            crm_store.get_customer(customer_id) if customer_id else None,
            extra={k: lead.get(k) for k in
                   ("fio_parent", "fio_child", "phone", "birthday", "age", "course", "branch")},
        )
        return crm_store.create_callback_request(
            customer_id=customer_id,
            conversation_id=conversation_id,
            channel=channel,
            kind="lead",
            reason=summary or "Заявка на запись",
            contact=contact,
            source=source or channel,
            idempotency_key=idempotency_key,
            last_message_id=crm_store.last_message_id(conversation_id) if conversation_id else None,
        )
    except Exception:
        logger.exception("crm: ошибка записи lead-заявки")
        return None


def ingest_no_answer(user_id: str, question: str, reason: str = "") -> None:
    """Дубль «пробела» базы знаний в ai_events (основной журнал — insights)."""
    if not user_id or not question:
        return
    try:
        channel = _channel_for_user(user_id)
        conv = crm_store.find_conversation(channel, user_id)
        crm_store.add_ai_event(
            "no_answer",
            conversation_id=conv["id"] if conv else None,
            customer_id=conv["customer_id"] if conv else None,
            detail={"question": question[:500], "reason": reason},
        )
    except Exception:
        logger.exception("crm: ошибка записи no_answer")
