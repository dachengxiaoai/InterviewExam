from pathlib import Path

import pytest

from src.config import load_config
from src.main import main
from src.response.formatter import render_text, with_sources
from src.types import QAResponse, SourceRef


def test_load_config_from_example(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    skill_root = tmp_path / "skill"
    skill_root.mkdir()
    (skill_root / "config.yaml.example").write_text(
        "database:\n  path: ./db.sqlite\nknowledge_base:\n  root_path: ./knowledge\n",
        encoding="utf-8",
    )
    monkeypatch.delenv("ENTERPRISE_QA_DB_PATH", raising=False)
    monkeypatch.delenv("ENTERPRISE_QA_KB_PATH", raising=False)

    cfg = load_config(skill_root)
    assert cfg["db_path"].endswith("db.sqlite")
    assert cfg["kb_path"].endswith("knowledge")


def test_load_config_prefers_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    skill_root = tmp_path / "skill2"
    skill_root.mkdir()
    (skill_root / "config.yaml").write_text(
        "database:\n  path: ./ignored.db\nknowledge_base:\n  root_path: ./ignored_kb\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("ENTERPRISE_QA_DB_PATH", str(tmp_path / "from_env.db"))
    monkeypatch.setenv("ENTERPRISE_QA_KB_PATH", str(tmp_path / "from_env_kb"))

    cfg = load_config(skill_root)
    assert cfg["db_path"].endswith("from_env.db")
    assert cfg["kb_path"].endswith("from_env_kb")


def test_load_config_raises_when_missing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    skill_root = tmp_path / "skill3"
    skill_root.mkdir()
    monkeypatch.delenv("ENTERPRISE_QA_DB_PATH", raising=False)
    monkeypatch.delenv("ENTERPRISE_QA_KB_PATH", raising=False)

    with pytest.raises(ValueError):
        load_config(skill_root)


def test_render_text_with_sources():
    resp = with_sources(
        "答案",
        [SourceRef("db", "employees 表", "employee_id=EMP-001"), SourceRef("kb", "hr_policies.md", "请假类型")],
    )
    text = render_text(resp)
    assert "答案" in text
    assert "来源" in text
    assert "employees 表" in text
    assert "hr_policies.md" in text


def test_render_text_without_sources():
    text = render_text(QAResponse(answer="仅答案"))
    assert text == "仅答案"


def test_main_prints_response(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture):
    class _DummyEngine:
        def answer(self, query: str) -> QAResponse:
            return QAResponse(answer=f"echo:{query}")

    monkeypatch.setattr("src.main.build_engine", lambda: _DummyEngine())
    monkeypatch.setattr("sys.argv", ["main.py", "测试问题"])
    main()
    output = capsys.readouterr().out
    assert "echo:测试问题" in output
