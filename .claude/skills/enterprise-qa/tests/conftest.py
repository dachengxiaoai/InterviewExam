import sqlite3
from pathlib import Path

import pytest

from src.orchestrator import EnterpriseQA


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory, repo_root: Path) -> Path:
    db_path = tmp_path_factory.mktemp("db") / "enterprise.db"
    conn = sqlite3.connect(db_path)
    schema = (repo_root / "enterprise-qa-data" / "schema.sql").read_text(encoding="utf-8")
    seed = (repo_root / "enterprise-qa-data" / "seed_data.sql").read_text(encoding="utf-8")
    conn.executescript(schema)
    conn.executescript(seed)
    conn.commit()
    conn.close()
    return db_path


@pytest.fixture(scope="session")
def kb_path(repo_root: Path) -> Path:
    return repo_root / "enterprise-qa-data" / "knowledge"


@pytest.fixture()
def engine(test_db_path: Path, kb_path: Path) -> EnterpriseQA:
    return EnterpriseQA(str(test_db_path), str(kb_path))
