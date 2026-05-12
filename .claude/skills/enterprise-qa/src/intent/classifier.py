import re

from src.types import IntentResult, IntentType


def classify(query: str) -> IntentResult:
    q = query.strip()
    if not q:
        return IntentResult(IntentType.CLARIFY, reason="empty query")

    entities = {}
    for name in ["张三", "李四", "王五", "赵六", "钱七", "周九", "孙八", "吴十", "CEO"]:
        if name in q:
            entities["name"] = name
            break

    if re.search(r"select|drop|delete|insert|update", q, re.IGNORECASE):
        return IntentResult(IntentType.REJECT, entities=entities, reason="malicious-like SQL input")

    if "最近有什么事" in q or "最近有什么" in q:
        return IntentResult(IntentType.CLARIFY, entities=entities, reason="ambiguous recency scope")

    if re.search(r"EMP-\d{3}", q, re.IGNORECASE):
        return IntentResult(IntentType.DB_ONLY, entities=entities, reason="employee id lookup")

    if "晋升" in q and entities.get("name"):
        return IntentResult(IntentType.HYBRID, entities=entities, reason="promotion requires rule and facts")

    kb_keywords = ["年假", "报销", "制度", "扣钱", "迟到规则", "全员大会", "技术同步会"]
    db_keywords = ["部门", "邮箱", "上级", "负责哪些项目", "多少人", "迟到几次", "绩效", "在研项目"]

    if "扣钱" in q or "年假" in q:
        return IntentResult(IntentType.KB_ONLY, entities=entities, reason="policy keyword has higher priority")

    hit_kb = any(k in q for k in kb_keywords)
    hit_db = any(k in q for k in db_keywords)

    if hit_db and hit_kb:
        return IntentResult(IntentType.HYBRID, entities=entities, reason="contains both db and kb keywords")
    if hit_kb:
        return IntentResult(IntentType.KB_ONLY, entities=entities, reason="policy/document question")
    if hit_db:
        return IntentResult(IntentType.DB_ONLY, entities=entities, reason="structured data question")

    return IntentResult(IntentType.CLARIFY, entities=entities, reason="intent not clear")
