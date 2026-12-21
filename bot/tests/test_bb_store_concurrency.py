"""Regression tests for concurrent BigBen SQLite access from worker threads."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from app.config import settings
from app.platform import bb_store


def test_concurrent_initialization_and_sync_writes_share_file_database(tmp_path, monkeypatch):
    db_path = tmp_path / "bigben.sqlite3"
    monkeypatch.setattr(settings, "DB_PATH", str(db_path))
    bb_store._local.conn = None

    workers = 16
    start = Barrier(workers)

    def write(index: int) -> int:
        start.wait()
        run_id = bb_store.sync_run_start("filials", "full")
        bb_store.upsert_filial({"id": index + 1, "caption": f"Филиал {index}"})
        return run_id

    with ThreadPoolExecutor(max_workers=workers) as pool:
        run_ids = list(pool.map(write, range(workers)))

    assert len(set(run_ids)) == workers
    assert len(bb_store._rows("SELECT id FROM sync_runs")) == workers
    assert len(bb_store._rows("SELECT id FROM bb_filials")) == workers
    assert bb_store._db().execute("PRAGMA busy_timeout").fetchone()[0] >= 30_000
