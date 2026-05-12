import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from src.types import QAResponse


class QALogger:
    """Append-only JSONL logger for QA events; no-op when path is None."""

    def __init__(self, path: Path | None):
        self.path = path
        self._lock = Lock()

    def record(
        self,
        *,
        query: str,
        response: QAResponse,
        cache_hit: bool,
        elapsed_ms: float,
    ) -> None:
        if self.path is None:
            return
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "query": query,
            "confidence": response.confidence,
            "ref_count": len(response.references),
            "answer_chars": len(response.answer),
            "need_clarification": response.need_clarification,
            "cache_hit": cache_hit,
            "elapsed_ms": round(elapsed_ms, 2),
        }
        line = json.dumps(payload, ensure_ascii=False)
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(line + "\n")
