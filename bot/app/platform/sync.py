"""Sync engine BigBen → read-model.

Режимы:
- full: полная выгрузка (первый запуск и периодическая сверка);
- incremental: updated_since от момента предыдущего успешного прогона.

Каждый прогон фиксируется в sync_runs (duration/processed/failed/status) —
это основа мониторинга интеграции. Ошибка синхронизации одной сущности не
отменяет остальные: школе важнее свежее расписание, чем отсутствие платежей.

Важно про updated_since (из документации BigBen): у legacy-записей поле
изменения — заглушка, они никогда не попадут в инкремент. Поэтому
инкремент только ДОГОНЯЕТ полную копию, а reconciliation (full) периодически
переписывает всё.
"""
from __future__ import annotations

import asyncio
import time
import logging
import sqlite3
from datetime import datetime, timedelta, timezone

from app.config import settings
from app.platform import bb_store
from app.platform.bigben_v2 import BigBenError, get_bigben_v2

logger = logging.getLogger(__name__)

_STATE_KEY_PREFIX = "sync:last_success:"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _last_success(kind: str) -> str | None:
    rows = bb_store._rows(
        "SELECT finished_at FROM sync_runs WHERE kind=? AND status='ok'"
        " ORDER BY id DESC LIMIT 1", (kind,))
    return rows[0]["finished_at"] if rows else None


class _PartialWriteError(Exception):
    def __init__(self, processed: int, cause: Exception) -> None:
        self.processed = processed
        self.cause = cause
        super().__init__(type(cause).__name__)


async def _upsert_items(items: list[dict], upsert) -> int:
    processed = 0
    for item in items:
        try:
            await asyncio.to_thread(upsert, item)
        except Exception as exc:
            # Each row is committed independently. Keep accurate progress in
            # the failed run; its next incremental still starts from last ok.
            raise _PartialWriteError(processed, exc) from exc
        processed += 1
    return processed


async def sync_filials() -> int:
    client = get_bigben_v2()
    items = await client.filials()
    return await _upsert_items(items, bb_store.upsert_filial)


async def sync_groups(updated_since: str | None = None) -> int:
    client = get_bigben_v2()
    items = await client.groups(updated_since=updated_since)
    return await _upsert_items(items, bb_store.upsert_group)


async def sync_lessons(updated_since: str | None = None) -> int:
    client = get_bigben_v2()
    today = datetime.now(timezone.utc).date()
    date_to = (today + timedelta(days=settings.BIGBEN_LESSONS_WINDOW_DAYS)).isoformat()
    items = await client.lessons(today.isoformat(), date_to, updated_since=updated_since)
    return await _upsert_items(items, bb_store.upsert_lesson)


async def sync_students(updated_since: str | None = None) -> int:
    client = get_bigben_v2()
    items = await client.students(updated_since=updated_since)
    return await _upsert_items(items, bb_store.upsert_student)


async def sync_payments() -> int:
    client = get_bigben_v2()
    today = datetime.now(timezone.utc).date()
    date_from = (today - timedelta(days=92)).isoformat()
    items = await client.payments(date_from=date_from, date_to=today.isoformat())
    return await _upsert_items(items, bb_store.upsert_payment)


_KINDS = {
    "filials": sync_filials,
    "groups": sync_groups,
    "lessons": sync_lessons,
    "students": sync_students,
    "payments": sync_payments,
}
_INCREMENTAL_KINDS = ("groups", "lessons", "students")


async def run_sync(kind: str, mode: str) -> dict:
    """Один прогон синхронизации сущности. Возвращает статистику."""
    try:
        run_id = await asyncio.to_thread(bb_store.sync_run_start, kind, mode)
    except Exception as exc:
        # Do not run an untracked sync. One unavailable journal write must
        # not cancel independent entities (especially payments) in run_all.
        logger.exception("sync %s: не удалось записать начало прогона", kind)
        return {"kind": kind, "mode": mode, "status": "failed", "processed": 0,
                "failed": 1, "error": f"journal_start: {type(exc).__name__}"}
    processed, failed, error = 0, 0, ""
    try:
        fn = _KINDS[kind]
        if mode == "incremental" and kind in _INCREMENTAL_KINDS:
            processed = await fn(updated_since=await asyncio.to_thread(_last_success, kind))
        elif mode == "incremental":
            processed = await fn()
        else:
            processed = await fn() if kind not in _INCREMENTAL_KINDS else await fn(None)
        status = "ok"
    except _PartialWriteError as exc:
        processed = exc.processed
        failed, error, status = 1, repr(exc.cause), "failed"
        logger.exception("sync %s: ошибка записи после %d строк", kind, processed)
    except BigBenError as exc:
        failed, error, status = 1, f"{exc.code}: {exc}", "failed"
        logger.warning("sync %s: %s", kind, error)
    except Exception as exc:
        failed, error, status = 1, repr(exc), "failed"
        logger.exception("sync %s: неожиданная ошибка", kind)
    for attempt in range(2):
        try:
            await asyncio.to_thread(
                bb_store.sync_run_finish, run_id,
                status=status, processed=processed, failed=failed, error=error)
            break
        except Exception as exc:
            locked = (isinstance(exc, sqlite3.OperationalError)
                      and ("locked" in str(exc).lower() or "busy" in str(exc).lower()))
            if locked and attempt == 0:
                # Idempotent UPDATE of the same run, retry only transient
                # lock contention once after the transaction is cleaned up.
                await asyncio.sleep(0.05)
                continue
            logger.exception("sync %s: не удалось завершить журнал прогона", kind)
            # Never claim successful completion without a committed journal.
            status, failed = "failed", max(1, failed)
            journal_error = f"journal_finish: {type(exc).__name__}"
            error = f"{journal_error}; {error}" if error else journal_error
            break
    return {"kind": kind, "mode": mode, "status": status,
            "processed": processed, "failed": failed, "error": error}


async def run_all(mode: str) -> list[dict]:
    results = []
    for kind in _KINDS:
        results.append(await run_sync(kind, mode))
    ok = sum(1 for r in results if r["status"] == "ok")
    logger.info("sync %s: %d/%d сущностей ок, %s",
                mode, ok, len(results),
                {r["kind"]: r["processed"] for r in results})
    return results


def configured() -> bool:
    return bool(settings.BIGBEN_PUBLIC_API_KEY and settings.BIGBEN_PUBLIC_API_BASE)


async def _incremental_loop() -> None:
    # стартовая полная выгрузка, если read-model пуста
    fresh = await asyncio.to_thread(bb_store.freshness)
    last_full = time.monotonic()
    if fresh["groups"]["count"] == 0:
        logger.info("sync: read-model пуста — стартовая полная выгрузка")
        await run_all("full")
        last_full = time.monotonic()
    while True:
        await asyncio.sleep(max(1, settings.BIGBEN_SYNC_INTERVAL_MIN) * 60)
        try:
            # Периодическая полная выгрузка: страховка от изменений в CRM,
            # которые не двигают updated_at (записи учеников, участники
            # мероприятий и т.п.) — read-model не должна расходиться с CRM.
            full_every = max(30, settings.BIGBEN_FULL_SYNC_INTERVAL_MIN) * 60
            if time.monotonic() - last_full >= full_every:
                await run_all("full")
                last_full = time.monotonic()
            else:
                await run_all("incremental")
        except Exception:
            logger.exception("sync: ошибка цикла синхронизации")


async def _full_loop() -> None:
    while True:
        await asyncio.sleep(max(1, settings.BIGBEN_FULL_SYNC_HOURS) * 3600)
        try:
            await run_all("full")
        except Exception:
            logger.exception("sync: ошибка полной сверки")


def start() -> list[asyncio.Task]:
    """Фоновые задачи синхронизации (вызывается из scheduler.start())."""
    if not settings.BIGBEN_SYNC_ENABLED:
        logger.info("sync: выключен (BIGBEN_SYNC_ENABLED=false)")
        return []
    if not configured():
        logger.warning("sync: нет BIGBEN_PUBLIC_API_KEY — синхронизация не запущена")
        return []
    return [asyncio.create_task(_incremental_loop()), asyncio.create_task(_full_loop())]
