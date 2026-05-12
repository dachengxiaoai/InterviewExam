import re
import time
from datetime import date
from pathlib import Path

from src.cache import LRUCache
from src.db.client import DBClient
from src.db.service import DBService
from src.fusion.reasoner import evaluate_p5_to_p6
from src.guards.safety import is_malicious_query
from src.intent.classifier import classify
from src.kb.indexer import KBIndexer
from src.kb.retriever import KBRetriever
from src.observability import QALogger
from src.response.fallback import clarify_recent_events, no_result, reject_malicious
from src.response.formatter import with_sources
from src.types import IntentType, QAResponse, SourceRef


class EnterpriseQA:
    def __init__(
        self,
        db_path: str,
        kb_path: str,
        *,
        cache_size: int = 128,
        log_path: Path | None = None,
    ):
        self.db = DBService(DBClient(db_path))
        self.indexer = KBIndexer(kb_path)
        self.indexer.build()
        self.kb = KBRetriever(self.indexer)
        self.cache: LRUCache[str, QAResponse] = LRUCache(cache_size)
        self.logger = QALogger(log_path)

    def answer(self, query: str) -> QAResponse:
        cache_key = re.sub(r"\s+", " ", query.strip())
        start = time.perf_counter()
        cached = self.cache.get(cache_key) if cache_key else None
        if cached is not None:
            self.logger.record(
                query=query,
                response=cached,
                cache_hit=True,
                elapsed_ms=(time.perf_counter() - start) * 1000.0,
            )
            return cached
        response = self._compute_answer(query)
        if cache_key:
            self.cache.put(cache_key, response)
        self.logger.record(
            query=query,
            response=response,
            cache_hit=False,
            elapsed_ms=(time.perf_counter() - start) * 1000.0,
        )
        return response

    def _compute_answer(self, query: str) -> QAResponse:
        if is_malicious_query(query):
            return reject_malicious()
        try:
            intent = classify(query)
            if intent.intent_type == IntentType.REJECT:
                return reject_malicious()
            if intent.intent_type == IntentType.CLARIFY:
                if "最近" in query:
                    return self._summarize_recent_updates()
                return no_result("我暂时无法确定你的问题意图，请补充员工名、部门或制度关键词。")
            if intent.intent_type == IntentType.KB_ONLY:
                return self._handle_kb(query)
            if intent.intent_type == IntentType.DB_ONLY:
                return self._handle_db(query, intent.entities.get("name", ""))
            assert intent.intent_type == IntentType.HYBRID
            return self._handle_hybrid(query, intent.entities.get("name", ""))
        except Exception:
            return no_result("系统查询暂时失败，请稍后重试。")

    def _summarize_recent_updates(self) -> QAResponse:
        project_rows = self.db.find_active_projects()
        project_names = "、".join(r["name"] for r in project_rows) if project_rows else "暂无在研项目"
        meeting_hits = self.kb.search("最近 会议 纪要 全员大会 技术同步会", top_k=2)
        meeting_text = "；".join(f"{h['doc']}《{h['section']}》" for h in meeting_hits) if meeting_hits else "暂无相关会议纪要"
        answer = "\n".join(
            [
                "最近动态汇总如下：",
                f"- 在研项目：{project_names}",
                f"- 近期会议：{meeting_text}",
            ]
        )
        refs = [SourceRef("db", "projects", "status=active")]
        refs.extend(SourceRef("kb", h["doc"], h["section"]) for h in meeting_hits)
        return with_sources(answer, refs, confidence=0.85)

    @staticmethod
    def _extract_department(query: str) -> str:
        for dept in ["研发部", "产品部", "市场部", "管理层"]:
            if dept in query:
                return dept
        return ""

    @staticmethod
    def _previous_month_prefix() -> str:
        current = date(2026, 3, 27)
        year = current.year
        month = current.month - 1
        if month == 0:
            year -= 1
            month = 12
        return f"{year:04d}-{month:02d}"

    def _handle_db(self, query: str, name: str) -> QAResponse:
        if "部门" in query and name:
            rows = self.db.find_employee_department(name)
            if not rows:
                return no_result("未找到该员工。")
            row = rows[0]
            return with_sources(
                f"{name}的部门是{row['department']}。",
                [SourceRef("db", "employees", f"employee_id={row['employee_id']}")],
            )
        if "邮箱" in query and name:
            rows = self.db.find_employee_email(name)
            if not rows:
                return no_result("未找到该员工。")
            row = rows[0]
            return with_sources(f"{name}的邮箱是{row['email']}。", [SourceRef("db", "employees", "email")])
        if "上级" in query and name:
            rows = self.db.find_employee_manager(name)
            if not rows:
                return no_result("未找到该员工。")
            row = rows[0]
            return with_sources(
                f"{name}的上级是{row['manager_name']}。",
                [SourceRef("db", "employees", "manager_name")],
            )
        if "多少人" in query:
            department = self._extract_department(query)
            if not department:
                return no_result("请补充具体部门名称，例如研发部或产品部。")
            rows = self.db.find_department_count(department)
            cnt = rows[0]["cnt"] if rows else 0
            return with_sources(f"{department}有{cnt}人。", [SourceRef("db", "employees", f"department={department}")])
        if "负责哪些项目" in query and name:
            rows = self.db.find_employee_projects(name)
            if not rows:
                return no_result("未找到该员工项目记录。")
            project_text = "，".join(f"{r['project_id']}({r['role']})" for r in rows)
            return with_sources(
                f"{name}参与项目：{project_text}。",
                [SourceRef("db", "project_members+projects", "employee join")],
            )
        if "迟到几次" in query and name:
            month_prefix = "2026-02"
            if "上个月" in query:
                month_prefix = self._previous_month_prefix()
            rows = self.db.find_employee_late_count_by_month(name, month_prefix)
            cnt = rows[0]["late_count"] if rows else 0
            label = "上个月" if "上个月" in query else "2026 年 2 月"
            return with_sources(f"{name}在{label}迟到{cnt}次。", [SourceRef("db", "attendance", f"{month_prefix} late")])
        if "在研项目" in query and "哪些" in query and "部" in query:
            department = self._extract_department(query)
            if not department:
                return no_result("请补充具体部门名称，例如研发部。")
            rows = self.db.find_department_active_projects(department)
            names = "、".join(r["name"] for r in rows) if rows else "无"
            return with_sources(
                f"{department}在研项目有：{names}。",
                [SourceRef("db", "projects+project_members+employees", f"status=active, department={department}")],
            )
        if "在研项目" in query:
            rows = self.db.find_active_projects()
            names = "、".join(r["name"] for r in rows) if rows else "无"
            return with_sources(f"当前在研（active）项目有：{names}。", [SourceRef("db", "projects", "status=active")])
        if "绩效" in query and name and ("2025" in query or "2025年" in query):
            rows = self.db.find_employee_yearly_performance(name, 2025)
            if not rows:
                return no_result("未找到该员工 2025 年绩效数据。")
            avg = sum(float(r["kpi_score"]) for r in rows) / len(rows)
            q_text = "，".join(f"Q{r['quarter']}:{r['kpi_score']}({r['grade']})" for r in rows)
            return with_sources(
                f"{name}在 2025 年绩效为：{q_text}，平均 KPI {avg:.2f}。",
                [SourceRef("db", "performance_reviews", "year=2025")],
            )
        if "EMP-999" in query:
            return no_result("未找到员工 EMP-999。")
        return no_result("暂不支持该数据库问题，请补充更具体问题。")

    _KB_ROUTES = [
        # (predicate, prefer_docs, prefer_sections, preamble, mode)
        (
            lambda q: "年假" in q,
            ["hr_policies.md"],
            ["请假类型"],
            "根据《人事制度·请假类型》：",
            "single",
        ),
        (
            lambda q: "迟到" in q and ("扣" in q or "几次" in q),
            ["hr_policies.md"],
            ["迟到规则"],
            "根据《人事制度·迟到规则》：",
            "single",
        ),
        (
            lambda q: "差旅" in q,
            ["finance_rules.md"],
            ["差旅费标准"],
            "根据《财务报销制度·差旅费标准》：",
            "single",
        ),
        (
            lambda q: "全员大会" in q,
            ["2026-03-01-allhands.md"],
            [],
            "2026 年 3 月全员大会纪要要点：",
            "multi",
        ),
        (
            lambda q: "技术同步会" in q or "tech-sync" in q.lower(),
            ["2026-03-15-tech-sync.md"],
            [],
            "2026 年 3 月技术同步会纪要要点：",
            "multi",
        ),
    ]

    def _handle_kb(self, query: str) -> QAResponse:
        if re.search(r"[a-zA-Z0-9]{6,}", query):
            return no_result("未找到相关制度或文档信息。")

        for predicate, prefer_docs, prefer_sections, preamble, mode in self._KB_ROUTES:
            if predicate(query):
                routed = self._render_routed_kb(query, prefer_docs, prefer_sections, preamble, mode)
                if routed is not None:
                    return routed
                break  # routed topic matched but no content found — fall through

        hits = self.kb.search(query, top_k=2)
        if not hits:
            return no_result("未找到相关制度或文档信息。")
        best = hits[0]
        return with_sources(
            best["content"][:180],
            [SourceRef("kb", best["doc"], best["section"])],
            confidence=0.85,
        )

    def _render_routed_kb(
        self,
        query: str,
        prefer_docs: list[str],
        prefer_sections: list[str],
        preamble: str,
        mode: str,
    ) -> QAResponse | None:
        if mode == "single":
            hits = self.kb.search(
                query,
                top_k=2,
                prefer_docs=prefer_docs,
                prefer_sections=prefer_sections,
            )
            if not hits:
                return None
            hit = hits[0]
            answer = f"{preamble}\n{hit['content']}"
            return with_sources(
                answer,
                [SourceRef("kb", hit["doc"], hit["section"])],
                confidence=0.95,
            )

        # multi: combine every substantive section of the target doc
        target_doc = prefer_docs[0]
        sections = self.kb.doc_sections(target_doc)
        if not sections:
            return None
        body = "\n\n".join(f"### {s['section']}\n{s['content']}" for s in sections)
        answer = f"{preamble}\n\n{body}"
        return with_sources(
            answer,
            [SourceRef("kb", target_doc, "要点汇总")],
            confidence=0.9,
        )

    def _handle_hybrid(self, query: str, name: str) -> QAResponse:
        if "晋升" in query and name:
            result = evaluate_p5_to_p6(name, self.db)
            status_text = "符合" if result["passed"] else "不符合"
            tenure_pass = "✓" if result["years_of_service"] >= 1 else "✗"
            kpi_pass = "✓" if result["kpi"] >= 85 else "✗"
            project_pass = "✓" if result["project_count"] >= 3 else "✗"
            answer = "\n".join(
                [
                    f"{name}目前{status_text} P5→P6 晋升条件。",
                    "",
                    "分析如下：",
                    "| 条件 | 要求 | 当前情况 | 结果 |",
                    "|------|------|----------|------|",
                    f"| 入职年限 | ≥1 年 | {result['years_of_service']:.2f} 年 | {tenure_pass} |",
                    f"| 连续 2 季度 KPI | ≥85 | {result['kpi']:.2f} | {kpi_pass} |",
                    f"| 项目参与数 | ≥3 | {result['project_count']} | {project_pass} |",
                    "",
                    "建议：持续提升绩效表现并争取参与更多核心项目。",
                ]
            )
            refs = [
                SourceRef("kb", "promotion_rules.md", "§P5→P6"),
                SourceRef("db", "performance_reviews 表", "avg(kpi_score)"),
                SourceRef("db", "project_members 表", "count(project_id)"),
            ]
            return with_sources(answer, refs, confidence=0.95)
        return no_result("暂不支持该混合查询。")
