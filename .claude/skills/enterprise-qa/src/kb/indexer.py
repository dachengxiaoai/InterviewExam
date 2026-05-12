from pathlib import Path

from rank_bm25 import BM25Okapi

from src.kb.parser import parse_markdown_sections


class KBIndexer:
    def __init__(self, kb_root: str):
        self.kb_root = Path(kb_root)
        self.chunks = []
        self.tokens = []
        self.bm25 = None

    def build(self) -> None:
        files = list(self.kb_root.glob("*.md")) + list((self.kb_root / "meeting_notes").glob("*.md"))
        for path in files:
            for section in parse_markdown_sections(path):
                content = section["content"].strip()
                if not content:
                    continue
                chunk = {
                    "doc": path.name,
                    "section": section["title"],
                    "content": content,
                }
                self.chunks.append(chunk)
                self.tokens.append(self._tokenize(f"{section['title']} {content}"))
        self.bm25 = BM25Okapi(self.tokens) if self.tokens else None

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        text = text.lower()
        return [tok for tok in text.replace("：", " ").replace("，", " ").replace("。", " ").split() if tok]
