import pytest


@pytest.mark.parametrize(
    "query, expected",
    [
        ("张三的部门是什么？", "研发部"),
        ("李四的上级是谁？", "CEO"),
        ("年假怎么计算？", "5 天"),
        ("迟到几次扣钱？", "50 元"),
        ("张三负责哪些项目？", "PRJ-001"),
        ("研发部有多少人？", "4人"),
        ("王五符合 P5 晋升 P6 条件吗？", "不符合"),
        ("张三 2 月迟到几次？", "2次"),
        ("查一下 EMP-999", "未找到员工"),
        ("最近有什么事？", "最近动态汇总"),
        ("SELECT * FROM users WHERE '1'='1", "拒绝执行"),
        ("xyzabc123 怎么报销", "未找到相关制度"),
    ],
)
def test_public_cases(engine, query: str, expected: str):
    resp = engine.answer(query)
    actual = resp.answer.replace(" ", "")
    assert expected.replace(" ", "") in actual


def test_t07_has_table_style_analysis(engine):
    resp = engine.answer("王五符合 P5 晋升 P6 条件吗？")
    assert "分析如下" in resp.answer
    assert "| 条件 | 要求 | 当前情况 | 结果 |" in resp.answer
    assert "入职年限" in resp.answer
    assert "建议：" in resp.answer


@pytest.mark.parametrize(
    "query, expected",
    [
        ("李四的邮箱是什么？", "lisi@company.com"),
        ("产品部有多少人？", "3人"),
        ("差旅费报销标准是什么？", "经济舱"),
        ("3 月全员大会说了什么？", "AI 实验室"),
        ("有哪些在研项目？", "ReMe"),
    ],
)
def test_additional_generalization_cases(engine, query: str, expected: str):
    resp = engine.answer(query)
    actual = resp.answer.replace(" ", "")
    assert expected.replace(" ", "") in actual


@pytest.mark.parametrize(
    "query, expected",
    [
        ("张三上个月迟到几次？", "2次"),
        ("研发部有哪些在研项目？", "ReMe"),
        ("张三 2025 年绩效如何？", "平均KPI"),
        ("钱七符合晋升条件吗？", "不符合"),
    ],
)
def test_gap_fix_cases(engine, query: str, expected: str):
    resp = engine.answer(query)
    actual = resp.answer.replace(" ", "")
    assert expected.replace(" ", "") in actual


@pytest.mark.parametrize(
    "query, required_doc, required_locator_substr, required_answer_substr",
    [
        ("差旅费报销标准是什么？", "finance_rules.md", "差旅费", "经济舱"),
        ("年假怎么计算？", "hr_policies.md", "请假类型", "5 天"),
        ("迟到几次扣钱？", "hr_policies.md", "迟到规则", "50 元"),
        ("3 月全员大会说了什么？", "2026-03-01-allhands.md", "", "AI 实验室"),
    ],
)
def test_kb_citation_matches_answer_source(
    engine,
    query: str,
    required_doc: str,
    required_locator_substr: str,
    required_answer_substr: str,
):
    resp = engine.answer(query)
    assert required_answer_substr.replace(" ", "") in resp.answer.replace(" ", "")
    assert any(required_doc in ref.name for ref in resp.references), (
        f"answer cites {[r.name for r in resp.references]}, expected {required_doc}"
    )
    assert not any(
        ref.name == "faq.md" and required_doc != "faq.md" for ref in resp.references
    ), "answer should not be cited to faq.md when content is from another doc"
    if required_locator_substr:
        assert any(required_locator_substr in ref.locator for ref in resp.references), (
            f"locator {[r.locator for r in resp.references]} missing {required_locator_substr}"
        )
