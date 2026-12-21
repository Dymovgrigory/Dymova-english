from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from app.platform import bb_store


def test_concurrent_sync_writes_and_first_connection_setup(tmp_path, monkeypatch):
    """Worker threads can initialize and write the shared SQLite DB together."""
    monkeypatch.setattr("app.config.settings.DB_PATH", str(tmp_path / "bigben.db"))
    bb_store._local.conn = None
    workers = 12
    barrier = Barrier(workers)

    def write(index: int) -> tuple[int, int]:
        barrier.wait()
        run_id = bb_store.sync_run_start("filials", "incremental")
        bb_store.upsert_filial({"id": index, "caption": f"Branch {index}"})
        return run_id, index

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(write, range(workers)))

    try:
        assert len({run_id for run_id, _ in results}) == workers
        assert len(bb_store.last_sync_runs(workers)) == workers
        assert len(bb_store.list_filials()) == workers
    finally:
        conn = getattr(bb_store._local, "conn", None)
        if conn is not None:
            conn.close()
            bb_store._local.conn = None
