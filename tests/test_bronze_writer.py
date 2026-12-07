import pyarrow as pa
import pytest

from lakehouse.ingestion import bronze_writer


class FakeDeltaTable:
    exists = False
    batches = []
    current_version = -1

    @classmethod
    def is_deltatable(cls, *args, **kwargs):
        return cls.exists

    def __init__(self, *args, **kwargs):
        pass

    def to_pyarrow_table(self, columns=None):
        return pa.table({"_batch_id": self.batches})

    def version(self):
        return self.current_version


@pytest.fixture
def fake_storage(monkeypatch):
    FakeDeltaTable.exists = False
    FakeDeltaTable.batches = []
    FakeDeltaTable.current_version = -1

    write_calls = []

    monkeypatch.setattr(
        bronze_writer,
        "DeltaTable",
        FakeDeltaTable,
    )

    monkeypatch.setattr(
        bronze_writer,
        "get_storage_options",
        lambda: {"test": "options"},
    )

    monkeypatch.setattr(
        bronze_writer,
        "get_s3_uri",
        lambda path: f"s3://test/{path}",
    )

    def fake_read_source_batch(path, batch_id, ingested_at=None):
        return pa.table({
            "_batch_id": [batch_id, batch_id],
            "application_id": ["TEST-001", "TEST-002"],
        })

    monkeypatch.setattr(
        bronze_writer,
        "read_source_batch",
        fake_read_source_batch,
    )

    def fake_write_deltalake(
        table_uri,
        arrow_table,
        partition_by,
        mode,
        schema_mode=None,
        storage_options=None,
    ):
        write_calls.append({
            "mode": mode,
            "schema_mode": schema_mode,
        })

        FakeDeltaTable.exists = True
        FakeDeltaTable.current_version += 1

        FakeDeltaTable.batches.extend(
            arrow_table["_batch_id"].to_pylist()
        )

    monkeypatch.setattr(
        bronze_writer,
        "write_deltalake",
        fake_write_deltalake,
    )

    return write_calls


def test_first_write_and_append_and_duplicate_protection(
    tmp_path,
    fake_storage,
):
    source = tmp_path / "test.csv"
    source.write_text("synthetic test", encoding="utf-8")

    first = bronze_writer.write_bronze_batch(
        source,
        "batch_001",
    )

    assert first["rows_written"] == 2
    assert first["write_mode"] == "error"
    assert first["table_version"] == 0

    second = bronze_writer.write_bronze_batch(
        source,
        "batch_002",
    )

    assert second["rows_written"] == 2
    assert second["write_mode"] == "append"
    assert second["table_version"] == 1

    assert fake_storage == [
        {"mode": "error", "schema_mode": None},
        {"mode": "append", "schema_mode": "merge"},
    ]

    with pytest.raises(ValueError, match="already exists"):
        bronze_writer.write_bronze_batch(
            source,
            "batch_001",
        )

    assert fake_storage == [
        {"mode": "error", "schema_mode": None},
        {"mode": "append", "schema_mode": "merge"},
    ]


@pytest.mark.parametrize("batch_id", ["", "   "])
def test_empty_batch_id_is_rejected(tmp_path, batch_id):
    source = tmp_path / "test.csv"
    source.write_text("synthetic test", encoding="utf-8")

    with pytest.raises(ValueError, match="cannot be empty"):
        bronze_writer.write_bronze_batch(
            source,
            batch_id,
        )