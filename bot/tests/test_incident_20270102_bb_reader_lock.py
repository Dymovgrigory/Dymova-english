"""Regression: a ready WAL database must not take a writer slot to read schedule."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import sqlite3
import threading

from fastapi import FastAPI
import httpx
import pytest

from app.config import settings
from app.platform import bb_store, public_api


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "bb.db"
    monkeypatch.setattr(settings, "DB_PATH", str(path))
    monkeypatch.setattr(bb_store, "_local", threading.local())
    yield path
    conn = getattr(bb_store._local, "conn", None)
    if conn is not None:
        conn.close()
        bb_store._local.conn = None


def _close_current():
    conn = getattr(bb_store._local, "conn", None)
    if conn is not None:
        conn.close()
        bb_store._local.conn = None


def _seed():
    day = date.today().isoformat()
    bb_store.upsert_group({
        "id": 1, "caption": "English A1", "capacity": 8,
        "occupied": 5, "free_slots": 3, "filial": {"id": 10, "caption": "Branch"},
    })
    bb_store.upsert_lesson({
        "id": 55, "date": day, "starts_at": day + "T17:00:00+03:00",
        "ends_at": day + "T18:00:00+03:00",
        "group": {"id": 1, "caption": "English A1"},
        "filial": {"id": 10, "caption": "Branch"},
    })


def _short_timeout_connections(monkeypatch):
    """Real SQLite; shorten only the configured busy wait in this test."""
    connect = sqlite3.connect
    statements = []

    class ShortTimeout(sqlite3.Connection):
        def execute(self, sql, parameters=()):
            if sql == "PRAGMA busy_timeout=30000":
                sql = "PRAGMA busy_timeout=100"
            return super().execute(sql, parameters)

    def factory(*args, **kwargs):
        kwargs["factory"] = ShortTimeout
        conn = connect(*args, **kwargs)
        conn.set_trace_callback(statements.append)
        return conn

    monkeypatch.setattr(bb_store.sqlite3, "connect", factory)
    return statements


@pytest.mark.asyncio
async def test_real_schedule_readers_do_not_need_writer_lock(db_path, monkeypatch):
    _seed()
    _close_current()  # no ready worker connection; simulate fresh worker opens
    with sqlite3.connect(db_path, timeout=0.1) as writer:
        writer.execute("BEGIN IMMEDIATE")
        writer.execute("UPDATE bb_groups SET occupied=6,free_slots=2 WHERE id=1")
        statements = _short_timeout_connections(monkeypatch)
        app = FastAPI()
        app.include_router(public_api.router)
        try:
            # Actual handler uses asyncio.to_thread for list_groups,
            # list_lessons, lesson duration/meta/freshness. No real server/API.
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=app), base_url="http://test"
            ) as client:
                responses = await asyncio.gather(*(
                    client.get("/api/platform/schedule?days=1") for _ in range(3)
                ))
            assert [response.status_code for response in responses] == [200, 200, 200]
            for response in responses:
                data = response.json()
                assert data["data"][0]["lesson_id"] == 55
                assert data["data"][0]["free_slots"] == 3
                assert data["freshness"]["groups_synced_at"]
            assert writer.in_transaction  # write lock still held, not released for readers
            sql = "\n".join(statements).upper()
            assert "BEGIN IMMEDIATE" not in sql
            assert "CREATE TABLE" not in sql and "CREATE INDEX" not in sql
            assert "ALTER TABLE" not in sql and "JOURNAL_MODE=WAL" not in sql
            assert "SELECT" in sql
        finally:
            writer.rollback()


def test_readiness_contract_matches_fresh_schema(db_path):
    conn = bb_store._db()
    assert bb_store._schema_complete(conn)
    actual = {r["name"]: r["type"] for r in conn.execute("SELECT name,type FROM sqlite_master")
              if not r["name"].startswith("sqlite_")}
    assert {name for name, kind in actual.items() if kind == "table"} == set(bb_store._REQUIRED_COLUMNS)
    assert {name for name, kind in actual.items() if kind == "index"} == set(bb_store._REQUIRED_INDEXES)
    for table, required in bb_store._REQUIRED_COLUMNS.items():
        assert {r["name"] for r in conn.execute(f"PRAGMA table_info({table})")} == required


def test_missing_migration_columns_are_repaired_and_rows_retained(db_path):
    # The real legacy schema, before the existing paid-trial columns.
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript(bb_store._SCHEMA)
        conn.execute("INSERT INTO bb_groups(id,caption,synced_at) VALUES(1,'Synthetic','2027-01-02')")
    conn = bb_store._db()
    assert {r["name"] for r in conn.execute("PRAGMA table_info(bookings)")} >= {
        "invoice_id", "amount_kopecks"
    }
    assert {r["name"] for r in conn.execute("PRAGMA table_info(bb_group_meta)")} >= {
        "for_events", "cost_per_event", "title"
    }
    assert bb_store.list_groups()[0]["caption"] == "Synthetic"
    assert conn.execute("PRAGMA quick_check").fetchone()[0] == "ok"


def test_missing_index_is_recreated_not_false_ready(db_path):
    _seed()
    conn = bb_store._db()
    conn.execute("DROP INDEX idx_bb_lessons_group")
    conn.commit()
    _close_current()
    conn = bb_store._db()
    assert [r["name"] for r in conn.execute("PRAGMA index_info(idx_bb_lessons_group)")] == [
        "group_id", "date"
    ]
    assert len(bb_store.list_groups()) == 1


def test_missing_table_is_recreated_not_false_ready(db_path):
    _seed()
    conn = bb_store._db()
    conn.execute("DROP TABLE bb_payments")
    conn.commit()
    _close_current()
    conn = bb_store._db()
    assert conn.execute("SELECT COUNT(*) FROM bb_payments").fetchone()[0] == 0
    assert len(bb_store.list_groups()) == 1


def test_wrong_existing_index_is_not_false_ready(db_path):
    _seed()
    conn = bb_store._db()
    conn.execute("DROP INDEX idx_bb_groups_filial")
    conn.execute("CREATE INDEX idx_bb_groups_filial ON bb_groups(caption)")
    conn.commit()
    _close_current()
    # IF NOT EXISTS cannot safely repair a conflicting index. Fail explicitly,
    # do not drop/rewrite a user database index as a hidden side effect.
    with pytest.raises(RuntimeError, match="schema"):
        bb_store._db()
    assert getattr(bb_store._local, "conn", None) is None
    with sqlite3.connect(db_path) as check:
        assert [r[2] for r in check.execute("PRAGMA index_info(idx_bb_groups_filial)")] == ["caption"]
        assert check.execute("SELECT COUNT(*) FROM bb_groups").fetchone()[0] == 1


def test_missing_base_column_is_not_false_ready(db_path):
    _seed()
    conn = bb_store._db()
    conn.execute("ALTER TABLE bb_groups DROP COLUMN updated_at")
    conn.commit()
    _close_current()
    with pytest.raises(RuntimeError, match="schema"):
        bb_store._db()
    assert getattr(bb_store._local, "conn", None) is None


def test_concurrent_initial_schema_setup(db_path):
    barrier = threading.Barrier(8)

    def read(index):
        barrier.wait()
        try:
            conn = bb_store._db()
            assert conn.execute("PRAGMA quick_check").fetchone()[0] == "ok"
            return {r["name"] for r in conn.execute("PRAGMA table_info(bookings)")}
        finally:
            _close_current()

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(read, range(8)))
    assert all({"invoice_id", "amount_kopecks"} <= cols for cols in results)


def test_noop_migration_does_not_take_writer_slot(db_path):
    _seed()
    _close_current()
    writer = sqlite3.connect(db_path, timeout=0.1)
    reader = sqlite3.connect(db_path, timeout=0.1)
    try:
        writer.execute("BEGIN IMMEDIATE")
        reader.row_factory = sqlite3.Row
        statements = []
        reader.set_trace_callback(statements.append)
        bb_store._migrate_bookings(reader)
        assert writer.in_transaction and not reader.in_transaction
        assert not any("BEGIN" in stmt.upper() or "ALTER" in stmt.upper() for stmt in statements)
    finally:
        writer.close()
        reader.close()


def test_concurrent_missing_migration_rechecks_after_writer_claim(db_path):
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript(bb_store._SCHEMA)
    barrier = threading.Barrier(2)

    def migrate():
        with sqlite3.connect(db_path, timeout=5) as conn:
            conn.row_factory = sqlite3.Row
            barrier.wait()
            bb_store._migrate_bookings(conn)
            return {r["name"] for r in conn.execute("PRAGMA table_info(bookings)")}

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(migrate) for _ in range(2)]
        assert all({"invoice_id", "amount_kopecks"} <= f.result(timeout=10) for f in futures)


def test_failed_initial_setup_not_marked_ready_can_retry(db_path, monkeypatch):
    migrate = bb_store._migrate_bookings
    calls = []

    def first_fails(conn):
        calls.append(True)
        if len(calls) == 1:
            conn.execute("BEGIN IMMEDIATE")
            raise sqlite3.OperationalError("synthetic migration failure")
        return migrate(conn)

    monkeypatch.setattr(bb_store, "_migrate_bookings", first_fails)
    with pytest.raises(sqlite3.OperationalError) as error:
        bb_store._db()
    assert error.value  # retain traceback and prove no leaked writer claim
    assert getattr(bb_store._local, "conn", None) is None
    conn = bb_store._db()
    assert {"invoice_id", "amount_kopecks"} <= {
        r["name"] for r in conn.execute("PRAGMA table_info(bookings)")}
    assert conn.execute("PRAGMA quick_check").fetchone()[0] == "ok"
    assert len(calls) == 2


def test_new_database_at_same_path_not_false_ready(db_path, tmp_path):
    _seed()
    _close_current()
    replacement = tmp_path / "replacement.db"
    with sqlite3.connect(replacement) as conn:
        conn.execute("CREATE TABLE replacement_marker (id INTEGER)")
    replacement.replace(db_path)  # synthetic tmp copies only
    conn = bb_store._db()
    assert conn.execute("SELECT COUNT(*) FROM replacement_marker").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM bb_groups").fetchone()[0] == 0
    assert {"invoice_id", "amount_kopecks"} <= {
        r["name"] for r in conn.execute("PRAGMA table_info(bookings)")}


def test_memory_database_still_initializes_separate_connections(db_path, monkeypatch):
    monkeypatch.setattr(settings, "DB_PATH", ":memory:")
    for i in range(2):
        conn = bb_store._db()
        assert conn.execute("SELECT COUNT(*) FROM bb_groups").fetchone()[0] == 0
        assert {"invoice_id", "amount_kopecks"} <= {
            r["name"] for r in conn.execute("PRAGMA table_info(bookings)")}
        bb_store.upsert_group({"id": i + 1})
        _close_current()
