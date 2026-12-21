import sqlite3
import pytest
from sqlalchemy import select, inspect
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError
from app.db import initialize, Base
from app.operations import Movement, Stock, Priority, Task, Aid, Warehouse, Team
from app.inventory import change, balance, fulfill
from tools.backup import copy_checked
from tools.demo import seed, snapshot, database, run
from tools.schema import ddl


@pytest.fixture
def engine(tmp_path):
    e = database(tmp_path / "work.db")
    try:
        seed(e)
        yield e
    finally:
        e.dispose()


def test_85_backup_restore(tmp_path):
    before, after, restored = run(tmp_path)
    assert before == restored and before != after


def test_85_no_overwrite(tmp_path, engine):
    target = tmp_path / "keep.db"
    target.write_bytes(b"keep")
    with pytest.raises(FileExistsError):
        copy_checked(tmp_path / "work.db", target)
    assert target.read_bytes() == b"keep"


def test_85_invalid_source(tmp_path):
    src = tmp_path / "broken.db"
    src.write_bytes(b"not a database")
    with pytest.raises(sqlite3.DatabaseError):
        copy_checked(src, tmp_path / "copy.db")
    assert not (tmp_path / "copy.db").exists()


