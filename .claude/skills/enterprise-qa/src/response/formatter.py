from src.types import QAResponse, SourceRef


def with_sources(answer: str, refs: list[SourceRef], confidence: float = 1.0) -> QAResponse:
    return QAResponse(answer=answer, references=refs, confidence=confidence)


def render_text(resp: QAResponse) -> str:
    output = [resp.answer.strip()]
    if resp.references:
        src_text = " + ".join(f"{r.name} {r.locator}".strip() for r in resp.references)
        output.append(f"\n> 来源：{src_text}")
    return "\n".join(output)
