"""Synthetic regression tests for nullable BigBen balances and sync journal locks."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess

import pytest

from app.config import settings
from app.platform import bb_store, sync


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", str(tmp_path / "bb.db"))
    monkeypatch.setattr(bb_store, "_local", __import__("threading").local())
    conn = bb_store._db()
    conn.execute("PRAGMA busy_timeout=100")
    try:
        yield conn
    finally:
        conn.close()


def _student(sid=1, **extra):
    return {"id": sid, "fio": "Synthetic student", "phone": "+70000000001",
            "email": "", "active_groups": [{"id": 1}], **extra}


def _raw(sid=1):
    return bb_store._rows("SELECT * FROM bb_students WHERE id=?", (sid,))[0]


@pytest.mark.parametrize("balance", [
    {}, {"balance_kopecks": None}, {"balance_kopecks": True},
    {"balance_kopecks": False}, {"balance_kopecks": "123"},
    {"balance_kopecks": 12.5}, {"balance_kopecks": 0.0},
    {"balance_kopecks": {}}, {"balance_kopecks": []},
    {"balance_kopecks": 2**63}, {"balance_kopecks": -2**63 - 1},
])
def test_unknown_balance_preserves_previous_value_but_is_masked(store, balance):
    bb_store.upsert_student(_student(balance_kopecks=-12345))
    bb_store.upsert_student(_student(**balance))
    bb_store.upsert_student(_student(**balance))  # replay
    raw = _raw()
    assert raw["balance_kopecks"] == -12345  # old numeric cache, not current
    assert json.loads(raw["raw_json"]) == _student(**balance)
    row = bb_store.find_student_by_phone("+70000000001")
    assert row["balance_kopecks"] is None
    assert row["balance_known"] is False
    assert row["balance_synced_at"] is None
    assert bb_store.list_active_students()[0]["balance_kopecks"] is None
    # New student with unknown balance is identifiable, but has no balance.
    bb_store.upsert_student(_student(2, **balance, phone="+70000000002"))
    new = bb_store.find_student_by_phone("+70000000002")
    assert new["balance_kopecks"] is None and new["balance_known"] is False
    assert len(bb_store._rows("SELECT id FROM bb_students")) == 2


@pytest.mark.parametrize("value", [0, -12345, 12345, 2**63 - 1, -2**63])
def test_numeric_balance_explicit_zero_negative_and_recovery(store, value):
    bb_store.upsert_student(_student(balance_kopecks=None))
    bb_store.upsert_student(_student(balance_kopecks=value))
    row = bb_store.find_student_by_phone("+70000000001")
    assert row["balance_kopecks"] == value
    assert row["balance_known"] is True and row["balance_synced_at"] == row["synced_at"]
    assert _raw()["balance_kopecks"] == value


def test_legacy_missing_raw_balance_is_not_treated_as_known(store):
    store.execute("INSERT INTO bb_students(id,phone,balance_kopecks,raw_json,synced_at)"
                  " VALUES(1,'+70000000001',125,'{}','2026-12-01')")
    store.commit()
    row = bb_store.find_student_by_phone("+70000000001")
    assert row["balance_kopecks"] is None and not row["balance_known"]


def test_integrity_error_does_not_hold_writer_lock(store):
    run_id = bb_store.sync_run_start("students", "full")
    with pytest.raises(sqlite3.IntegrityError):
        bb_store.upsert_student(_student(fio=None, balance_kopecks=1))
    # The previous connection used to leave its implicit transaction open.
    assert not store.in_transaction
    def finish_in_other_worker():
        conn = bb_store._db()
        conn.execute("PRAGMA busy_timeout=100")
        try:
            bb_store.sync_run_finish(run_id, status="failed", processed=0,
                                       failed=1, error="synthetic")
        finally:
            conn.close()
    with ThreadPoolExecutor(max_workers=1) as pool:
        pool.submit(finish_in_other_worker).result(timeout=5)
    assert bb_store.last_sync_runs()[0]["status"] == "failed"
    assert not bb_store._rows("SELECT id FROM bb_students")


def test_real_external_writer_lock_recovery(store):
    other = sqlite3.connect(settings.DB_PATH, timeout=0.1)
    try:
        other.execute("BEGIN IMMEDIATE")
        with pytest.raises(sqlite3.OperationalError, match="locked"):
            bb_store.upsert_student(_student(balance_kopecks=10))
        assert not store.in_transaction
        other.rollback()
        bb_store.upsert_student(_student(balance_kopecks=10))
        assert _raw()["balance_kopecks"] == 10
    finally:
        other.close()


def test_failed_first_open_does_not_keep_unregistered_connection_locked(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", str(tmp_path / "bad-init.db"))
    monkeypatch.setattr(bb_store, "_local", __import__("threading").local())

    def broken_migration(conn):
        conn.execute("BEGIN IMMEDIATE")
        raise sqlite3.OperationalError("synthetic migration failure")

    monkeypatch.setattr(bb_store, "_migrate_bookings", broken_migration)
    with pytest.raises(sqlite3.OperationalError) as error:
        bb_store._db()
    # Keep the original traceback alive while proving the writer slot is free.
    assert error.value
    other = sqlite3.connect(settings.DB_PATH, timeout=0.1)
    try:
        other.execute("BEGIN IMMEDIATE")
        other.rollback()
    finally:
        other.close()


def test_caught_duplicate_does_not_hold_writer_lock(store):
    bb_store.record_webhook_event("synthetic", 1, {}, "", "event-key")
    _, duplicate = bb_store.record_webhook_event("synthetic", 1, {}, "", "event-key")
    assert duplicate and not store.in_transaction


def test_caught_booking_duplicate_does_not_hold_writer_lock(store):
    args = dict(parent_name="Synthetic", phone="+70000000001", child_name="Synthetic",
                child_age="", comment="", source="test", group_id=1, lesson_id=1,
                filial_id=None, idempotency_key="synthetic-booking-key")
    first, _ = bb_store.create_booking(**args)
    second, duplicate = bb_store.create_booking(**args)
    assert second == first and duplicate and not store.in_transaction


def test_invalid_non_json_balance_does_not_corrupt_raw_payload(store):
    bb_store.upsert_student(_student(balance_kopecks=100))
    before = _raw()
    for value in (float("nan"), float("inf"), -float("inf")):
        with pytest.raises(ValueError):
            bb_store.upsert_student(_student(balance_kopecks=value))
        assert _raw() == before and not store.in_transaction
    assert bb_store.find_student_by_phone("+70000000001")["balance_kopecks"] == 100


def test_missing_journal_row_cannot_be_reported_complete(store):
    with pytest.raises(RuntimeError, match="journal row"):
        bb_store.sync_run_finish(99999, status="ok", processed=1)
    assert not store.in_transaction


class FakeBigBen:
    def __init__(self, students):
        self._students = students
        self.payments_requested = False

    async def filials(self):
        return [{"id": 1}]

    async def groups(self, updated_since=None):
        return [{"id": 1}]

    async def lessons(self, *args, **kw):
        return [{"id": 1, "date": "2027-01-02"}]

    async def students(self, updated_since=None):
        return self._students

    async def payments(self, **kw):
        self.payments_requested = True
        return [{"id": 1, "student_id": 1, "amount_kopecks": 1000}]


@pytest.mark.asyncio
async def test_null_students_finish_ok_and_payments_continue(store, monkeypatch):
    fake = FakeBigBen([_student(balance_kopecks=None),
                       _student(2, balance_kopecks=-123), _student(3)])
    monkeypatch.setattr(sync, "get_bigben_v2", lambda: fake)
    result = await sync.run_all("full")
    assert [r["status"] for r in result] == ["ok"] * 5
    assert result[3]["processed"] == 3
    assert fake.payments_requested and len(bb_store._rows("SELECT id FROM bb_payments")) == 1
    assert {r["status"] for r in bb_store.last_sync_runs()} == {"ok"}


@pytest.mark.asyncio
async def test_failed_student_run_is_closed_and_payments_continue(store, monkeypatch):
    fake = FakeBigBen([_student(balance_kopecks=12),
                       _student(2, fio=None, balance_kopecks=0)])
    monkeypatch.setattr(sync, "get_bigben_v2", lambda: fake)
    result = await sync.run_all("full")
    assert [r["status"] for r in result] == ["ok", "ok", "ok", "failed", "ok"]
    assert fake.payments_requested
    assert len(bb_store.last_sync_runs()) == 5
    rows = {r["kind"]: r for r in bb_store.last_sync_runs()}
    assert rows["students"]["status"] == "failed" and rows["students"]["finished_at"]
    assert result[3]["processed"] == rows["students"]["processed"] == 1
    assert rows["payments"]["status"] == "ok"
    assert len(bb_store._rows("SELECT id FROM bb_students")) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("persistent", [False, True])
async def test_locked_journal_finish_does_not_abort_other_entities(store, monkeypatch, persistent):
    fake = FakeBigBen([_student(balance_kopecks=123)])
    monkeypatch.setattr(sync, "get_bigben_v2", lambda: fake)
    finish = bb_store.sync_run_finish
    attempts = 0

    def flaky_finish(run_id, **kw):
        nonlocal attempts
        kind = bb_store._rows("SELECT kind FROM sync_runs WHERE id=?", (run_id,))[0]["kind"]
        if kind == "students":
            attempts += 1
            if persistent or attempts == 1:
                raise sqlite3.OperationalError("database is locked")
        return finish(run_id, **kw)

    monkeypatch.setattr(bb_store, "sync_run_finish", flaky_finish)
    result = await sync.run_all("full")
    assert fake.payments_requested and result[-1]["status"] == "ok"
    assert attempts == 2  # bounded retry
    if persistent:
        assert result[3]["status"] == "failed"
        assert "journal_finish" in result[3]["error"]
        # It cannot truthfully be marked finished if the journal is unavailable.
        assert bb_store._rows("SELECT status FROM sync_runs WHERE kind='students'")[0]["status"] == "running"
    else:
        assert result[3]["status"] == "ok"
        assert bb_store._rows("SELECT status FROM sync_runs WHERE kind='students'")[0]["status"] == "ok"


@pytest.mark.asyncio
async def test_failed_journal_start_does_not_abort_payments(store, monkeypatch):
    fake = FakeBigBen([_student(balance_kopecks=123)])
    monkeypatch.setattr(sync, "get_bigben_v2", lambda: fake)
    start = bb_store.sync_run_start

    def flaky_start(kind, mode):
        if kind == "students":
            raise sqlite3.OperationalError("database is locked")
        return start(kind, mode)

    monkeypatch.setattr(bb_store, "sync_run_start", flaky_start)
    result = await sync.run_all("full")
    assert result[3]["status"] == "failed" and "journal_start" in result[3]["error"]
    assert result[-1]["status"] == "ok" and fake.payments_requested
    assert not bb_store._rows("SELECT id FROM bb_students")


def test_admin_balance_renderer_unknown_is_not_zero():
    if not shutil.which("node"):
        pytest.skip("Node is needed to execute the actual admin renderer")
    app_js = Path(__file__).parents[1] / "app/adminapp/app.js"
    index_html = app_js.with_name("index.html").read_text(encoding="utf-8")
    assert re.search(r'<script\s+src="app\.js\?v=[^"\s]+"></script>', index_html)
    source = app_js.read_text(encoding="utf-8")
    start = source.index("function schoolSectionHtml(")
    end = source.index("\nfunction customerCardHtml(", start)
    js = source[start:end] + """
    const esc = x => String(x);
    const fmtTime = x => String(x);
    for (const student of [
      {id:1,fio:"Synthetic",balance_known:false,balance_kopecks:null},
      {id:1,fio:"Synthetic",balance_known:false,balance_kopecks:12345},
      {id:1,fio:"Synthetic",balance_known:true,balance_kopecks:0,balance_synced_at:"2026-12-01"},
      {id:1,fio:"Synthetic",balance_known:true,balance_kopecks:-12345,balance_synced_at:"2026-12-01"},
    ]) console.log(schoolSectionHtml({bb_student:student}));
    """
    result = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True)
    rendered = [part.split("</dl>", 1)[0] for part in result.stdout.split('<div class="c360__section">')[1:]]
    assert len(rendered) == 4
    assert all("Нет данных" in part and "₽" not in part for part in rendered[:2])
    assert "0 ₽" in rendered[2] and "2026-12-01" in rendered[2]
    assert "-123,45 ₽" in rendered[3] and "2026-12-01" in rendered[3]
