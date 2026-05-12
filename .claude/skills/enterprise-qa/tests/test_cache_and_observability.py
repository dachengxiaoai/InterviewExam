"""Tests for the LRU answer cache and JSONL QA logger."""

import json
from pathlib import Path

import pytest

from src.cache import LRUCache
from src.observability import QALogger
from src.orchestrator import EnterpriseQA
from src.types import QAResponse, SourceRef


def test_lru_cache_basic_get_put():
    cache: LRUCache[str, int] = LRUCache(capacity=2)
    assert cache.get("a") is None
    cache.put("a", 1)
    cache.put("b", 2)
    assert cache.get("a") == 1
    assert cache.get("b") == 2
    assert cache.stats()["hits"] == 2
    assert cache.stats()["misses"] == 1


def test_lru_cache_eviction_evicts_oldest():
    cache: LRUCache[str, int] = LRUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")  # touch a → b becomes oldest
    cache.put("c", 3)  # should evict b
    assert cache.get("a") == 1
    assert cache.get("b") is None
    assert cache.get("c") == 3


def test_lru_cache_zero_capacity_is_noop():
    cache: LRUCache[str, int] = LRUCache(capacity=0)
    cache.put("a", 1)
    assert cache.get("a") is None
    assert len(cache) == 0


def test_lru_cache_negative_capacity_raises():
    with pytest.raises(ValueError):
        LRUCache(capacity=-1)


def test_lru_cache_put_updates_existing_value():
    cache: LRUCache[str, int] = LRUCache(capacity=2)
    cache.put("a", 1)
    cache.put("a", 99)
    assert cache.get("a") == 99
    assert len(cache) == 1


def test_engine_cache_returns_same_object_on_repeat(engine: EnterpriseQA):
    first = engine.answer("张三的部门是什么？")
    second = engine.answer("张三的部门是什么？")
    assert second is first  # identity proves cache hit
    stats = engine.cache.stats()
    assert stats["hits"] >= 1
    assert stats["size"] >= 1


def test_engine_cache_normalizes_whitespace(engine: EnterpriseQA):
    first = engine.answer("张三的部门是什么？")
    second = engine.answer("  张三的部门是什么？  ")
    third = engine.answer("张三的部门是什么？\n")
    assert second is first
    assert third is first


def test_engine_cache_short_circuits_db_after_first_call(engine: EnterpriseQA, monkeypatch):
    engine.answer("张三的部门是什么？")

    def _fail(_name):
        raise AssertionError("DB should not be called when cache hits")

    monkeypatch.setattr(engine.db, "find_employee_department", _fail)
    response = engine.answer("张三的部门是什么？")
    assert "研发部" in response.answer


def test_qa_logger_writes_jsonl_line(tmp_path: Path):
    log_path = tmp_path / "qa.jsonl"
    logger = QALogger(log_path)
    response = QAResponse(answer="ok", references=[SourceRef("db", "employees", "x")], confidence=0.9)
    logger.record(query="hi", response=response, cache_hit=False, elapsed_ms=12.34)

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    payload = json.loads(lines[0])
    assert payload["query"] == "hi"
    assert payload["ref_count"] == 1
    assert payload["answer_chars"] == 2
    assert payload["confidence"] == 0.9
    assert payload["cache_hit"] is False
    assert payload["elapsed_ms"] == 12.34
    assert "ts" in payload


def test_qa_logger_noop_when_path_is_none(tmp_path: Path):
    logger = QALogger(None)
    response = QAResponse(answer="ok")
    logger.record(query="hi", response=response, cache_hit=False, elapsed_ms=1.0)
    assert list(tmp_path.iterdir()) == []


def test_qa_logger_creates_parent_directory(tmp_path: Path):
    log_path = tmp_path / "nested" / "more" / "qa.jsonl"
    logger = QALogger(log_path)
    logger.record(query="q", response=QAResponse(answer="a"), cache_hit=False, elapsed_ms=0.1)
    assert log_path.exists()


def test_engine_logs_each_call_when_log_path_set(tmp_path: Path, test_db_path: Path, kb_path: Path):
    log_path = tmp_path / "qa.jsonl"
    engine = EnterpriseQA(str(test_db_path), str(kb_path), log_path=log_path)

    engine.answer("张三的部门是什么？")
    engine.answer("张三的部门是什么？")  # cache hit

    lines = log_path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    first, second = (json.loads(line) for line in lines)
    assert first["cache_hit"] is False
    assert second["cache_hit"] is True
    assert second["elapsed_ms"] <= first["elapsed_ms"] + 1e-3 or second["elapsed_ms"] < 5.0
