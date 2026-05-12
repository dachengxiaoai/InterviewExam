from pathlib import Path


def parse_markdown_sections(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    sections = []
    current_title = "文档开头"
    buffer = []
    for line in text.splitlines():
        if line.startswith("#"):
            if buffer:
                sections.append({"title": current_title, "content": "\n".join(buffer).strip()})
                buffer = []
            current_title = line.lstrip("#").strip()
        else:
            buffer.append(line)
    if buffer:
        sections.append({"title": current_title, "content": "\n".join(buffer).strip()})
    return sections
