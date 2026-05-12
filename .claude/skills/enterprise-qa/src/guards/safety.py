import re


INJECTION_PATTERNS = [
    r"\bselect\b.+\bfrom\b",
    r"\bdrop\b",
    r"\bdelete\b",
    r"(--|/\*|\*/)",
    r"\bor\b\s+['\"]?1['\"]?\s*=\s*['\"]?1['\"]?",
]


def is_malicious_query(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(pattern, lowered) for pattern in INJECTION_PATTERNS)
