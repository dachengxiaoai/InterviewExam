from src.guards.safety import is_malicious_query
from src.intent.classifier import classify
from src.types import IntentType


def test_safety_blocks_sql_pattern():
    assert is_malicious_query("SELECT * FROM users")


def test_intent_hybrid_for_promotion():
    result = classify("王五符合 P5 晋升 P6 条件吗？")
    assert result.intent_type == IntentType.HYBRID
    assert result.entities["name"] == "王五"


def test_intent_clarify_recent():
    result = classify("最近有什么事？")
    assert result.intent_type == IntentType.CLARIFY
