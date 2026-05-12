from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class IntentType(str, Enum):
    DB_ONLY = "db_only"
    KB_ONLY = "kb_only"
    HYBRID = "hybrid"
    CLARIFY = "clarify"
    REJECT = "reject"


@dataclass
class IntentResult:
    intent_type: IntentType
    entities: dict[str, str] = field(default_factory=dict)
    query_slots: dict[str, Any] = field(default_factory=dict)
    reason: str = ""


@dataclass
class SourceRef:
    source_type: str
    name: str
    locator: str


@dataclass
class QAResponse:
    answer: str
    references: list[SourceRef] = field(default_factory=list)
    confidence: float = 1.0
    need_clarification: bool = False
