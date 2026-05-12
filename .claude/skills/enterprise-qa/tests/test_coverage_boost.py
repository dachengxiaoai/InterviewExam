"""High-value tests to raise coverage on retriever, intent, orchestrator, and main."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.intent.classifier import classify
from src.kb.indexer import KBIndexer
from src.kb.retriever import KBRetriever
from src.main import build_engine
from src.types import IntentType


class _FakeBM25:
    def __init__(self, scores):
        self._scores = scores

    def get_scores(self, _tokens):
        return self._scores


def test_retriever_empty_query():
    indexer = KBIndexer.__new__(KBIndexer)
    indexer.chunks = []
    indexer.tokens = []
    indexer.bm25 = None
    retriever = KBRetriever(indexer)
    assert retriever.search("   ") == []


def test_retriever_bm25_fallback_when_overlap_zero():
    indexer = KBIndexer.__new__(KBIndexer)
    indexer.chunks = [
        {"doc": "a.md", "section": "A", "content": "alpha only"},
        {"doc": "b.md", "section": "B", "content": "beta only"},
    ]
    indexer.tokens = [["alpha"], ["beta"]]
    indexer.bm25 = _FakeBM25([0.9, 0.1])
    retriever = KBRetriever(indexer)

    hits = retriever.search("omega query")
    assert hits
    assert hits[0]["doc"] == "a.md"


def test_retriever_bm25_all_zero_returns_empty():
    indexer = KBIndexer.__new__(KBIndexer)
    indexer.chunks = [
        {"doc": "a.md", "section": "A", "content": "zzz"},
        {"doc": "b.md", "section": "B", "content": "yyy"},
    ]
    indexer.tokens = [["zzz"], ["yyy"]]
    indexer.bm25 = _FakeBM25([0.0, 0.0])
    retriever = KBRetriever(indexer)
    assert retriever.search("omega query") == []


def test_retriever_boosts_hr_policies_when_annual_leave_in_query():
    indexer = KBIndexer.__new__(KBIndexer)
    indexer.chunks = [
        {"doc": "faq.md", "section": "福利", "content": "年假怎么算 FAQ"},
        {"doc": "hr_policies.md", "section": "请假类型", "content": "年假规则正文"},
    ]
    indexer.tokens = [["x"], ["y"]]
    indexer.bm25 = None
    retriever = KBRetriever(indexer)
    hits = retriever.search("年假怎么计算？")
    assert hits[0]["doc"] == "hr_policies.md"


def test_retriever_empty_index_no_bm25():
    indexer = KBIndexer.__new__(KBIndexer)
    indexer.chunks = []
    indexer.tokens = []
    indexer.bm25 = None
    retriever = KBRetriever(indexer)
    assert retriever.search("anything") == []


def test_classifier_empty_strip():
    assert classify("  \t  ").intent_type == IntentType.CLARIFY


def test_classifier_unclear_sentence():
    r = classify("随便说点什么好呢")
    assert r.intent_type == IntentType.CLARIFY


def test_classifier_recent_ambiguous_phrase():
    r = classify("最近有什么事？")
    assert r.intent_type == IntentType.CLARIFY


def test_classifier_kb_db_hybrid_by_keywords():
    r = classify("研发部门的报销制度是怎样的？")
    assert r.intent_type == IntentType.HYBRID


def test_classifier_reject_update_keyword():
    assert classify("请执行 UPDATE users SET admin=1").intent_type == IntentType.REJECT


def test_orchestrator_how_many_without_department(engine):
    r = engine.answer("总共有多少人？")
    assert "部门" in r.answer or "补充" in r.answer


def test_orchestrator_clarify_plain_question(engine):
    r = engine.answer("随便问问")
    assert "无法确定" in r.answer


def test_orchestrator_department_when_db_returns_empty(engine, monkeypatch):
    monkeypatch.setattr(engine.db, "find_employee_department", lambda _name: [])
    r = engine.answer("张三的部门是什么？")
    assert "未找到该员工" in r.answer


def test_orchestrator_email_when_db_returns_empty(engine, monkeypatch):
    monkeypatch.setattr(engine.db, "find_employee_email", lambda _name: [])
    r = engine.answer("李四的邮箱是什么？")
    assert "未找到该员工" in r.answer


def test_orchestrator_manager_when_db_returns_empty(engine, monkeypatch):
    monkeypatch.setattr(engine.db, "find_employee_manager", lambda _name: [])
    r = engine.answer("李四的上级是谁？")
    assert "未找到该员工" in r.answer


def test_orchestrator_projects_when_db_returns_empty(engine, monkeypatch):
    monkeypatch.setattr(engine.db, "find_employee_projects", lambda _name: [])
    r = engine.answer("张三负责哪些项目？")
    assert "项目记录" in r.answer


def test_orchestrator_reject_via_classifier_not_guard(engine):
    r = engine.answer("insert into employees values ('x','y','z','p5','2020-01-01',null,null,'active');")
    assert "拒绝执行" in r.answer


def test_orchestrator_emp_id_lookup(engine):
    r = engine.answer("EMP-002 的人事信息")
    assert "暂不支持" in r.answer


def test_orchestrator_promotion_hybrid_without_name(engine):
    r = engine.answer("符合 P5 晋升 P6 条件吗")
    assert "无法确定" in r.answer


def test_orchestrator_kb_fallback_content_snippet(engine):
    r = engine.answer("公司制度文件里写什么？")
    assert len(r.answer) > 0


def test_orchestrator_kb_no_hits(engine, tmp_path, test_db_path):
    empty_kb = tmp_path / "empty_kb"
    empty_kb.mkdir()
    from src.orchestrator import EnterpriseQA

    eng = EnterpriseQA(str(test_db_path), str(empty_kb))
    r = eng.answer("年假怎么计算？")
    assert "未找到相关制度或文档信息" in r.answer


def test_build_engine_end_to_end(test_db_path: Path, kb_path: Path, monkeypatch):
    skill_root = Path(__file__).resolve().parents[1]

    monkeypatch.setattr(
        "src.main.load_config",
        lambda _root: {"db_path": str(test_db_path), "kb_path": str(kb_path)},
    )
    monkeypatch.chdir(skill_root)

    engine = build_engine()
    resp = engine.answer("张三的部门是什么？")
    assert "研发部" in resp.answer


def test_kb_handle_else_uses_best_content_snippet(engine, monkeypatch):
    monkeypatch.setattr(
        engine.kb,
        "search",
        lambda *_args, **_kwargs: [
            {"doc": "tech_docs.md", "section": "技术栈", "content": "Python FastAPI PostgreSQL Kafka"},
        ],
    )
    r = engine.answer("请摘录制度之外的内部文档要点说明")
    assert "Python" in r.answer or "FastAPI" in r.answer


def test_main_entry_point_subprocess():
    skill_root = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.main",
            "张三的部门是什么？",
        ],
        cwd=skill_root,
        capture_output=True,
        text=True,
        env=env,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        check=False,
    )
    assert proc.returncode == 0
    combined = proc.stdout + proc.stderr
    assert "研发部" in combined
