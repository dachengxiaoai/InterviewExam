from src.types import QAResponse, SourceRef


def no_result(message: str) -> QAResponse:
    return QAResponse(answer=message, references=[], confidence=1.0)


def clarify_recent_events() -> QAResponse:
    return QAResponse(
        answer="你问的“最近”范围不够明确。你是想看最近会议纪要，还是最近在研项目？",
        references=[SourceRef(source_type="kb", name="meeting_notes", locator="clarification")],
        confidence=0.8,
        need_clarification=True,
    )


def reject_malicious() -> QAResponse:
    return QAResponse(answer="检测到潜在注入/恶意查询，已拒绝执行。", references=[], confidence=1.0)
