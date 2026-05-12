---
name: enterprise-qa
description: >-
  企业智能问答：SQLite 结构化查询 + Markdown 知识库检索（BM25/重叠分），晋升类混合推理，回答带来源标注。
  在项目根指向 enterprise-qa-data 时配置 ENTERPRISE_QA_DB_PATH / ENTERPRISE_QA_KB_PATH 或使用同目录 config.yaml.example。
---

# Enterprise QA Skill

企业问答 Skill，支持数据库查询、知识库检索和混合推理，输出带来源标注。

## 宿主内使用要点（Claude Code / Cursor 等）

- **可直接作为仓库内 Skill 目录**：路径 `.claude/skills/enterprise-qa/` 符合笔试「Claude Code Skill」存放约定。
- **仓库根一键入口（推荐）**：在 `interview-exam/` 根目录执行 `scripts/setup.ps1`（或 `setup.sh`）后，用 `scripts/run-enterprise-qa.ps1 "你的问题"` / `scripts/run-enterprise-qa.sh "你的问题"`；脚本会自动指向 `enterprise-qa-data/enterprise.db` 与 `knowledge/`。
- **手动模式**：在 Skill 目录执行 `pip install -r requirements.txt`，并设置 `ENTERPRISE_QA_DB_PATH`、`ENTERPRISE_QA_KB_PATH`（或复制 `config.yaml.example` → `config.yaml`）。
- **Claude Code 斜杠命令**：项目已包含 `.claude/commands/enterprise-qa.md`；输入 `/enterprise-qa` 后按其中说明在终端执行 `scripts/run-enterprise-qa.*`。
- **OpenClaw**：见仓库 `extensions/enterprise-qa/README.md`。

## 功能覆盖

- 纯 DB 查询：员工字段、部门人数、项目列表、**部门在研项目**（部门 ∩ active）、**上月/指定月迟到**、**指定年度绩效明细**
- 纯 KB 查询：人事制度、财务制度、会议纪要、FAQ
- 混合查询：晋升条件判断（规则 + KPI + 项目数）；问句可不写「P5→P6」字样，只要能识别到人名且含「晋升」；回答含条件表 + **「建议：…」** 收尾
- 边界场景：**「最近有什么事？」** 返回在研项目 + 会议纪要摘录汇总（含来源）；其他模糊句仍澄清；SQL 注入拦截；查询异常时统一友好提示；上级回答**不暴露**经理/员工 ID

## 环境变量

- `ENTERPRISE_QA_DB_PATH`: SQLite 数据库路径
- `ENTERPRISE_QA_KB_PATH`: 知识库目录路径
- `ENTERPRISE_QA_LOG_PATH`（可选）: JSONL 问答日志输出路径；不设置则不记录日志

## 性能与可观测

- **LRU 答复缓存**（默认容量 128）：同一问句多次提问直接命中缓存，stats 通过 `engine.cache.stats()` 查看 `hits / misses / size / capacity`
- **JSONL 问答日志**：设置 `ENTERPRISE_QA_LOG_PATH` 后，每次问答追加一行 JSON，含时间戳、问题、命中缓存与否、耗时、来源数等

## 本地运行

```bash
# 推荐：仓库根目录
bash scripts/setup.sh
bash scripts/run-enterprise-qa.sh "张三的部门是什么？"

# 或在 skill 目录直接执行
cd .claude/skills/enterprise-qa
python -m src.main "张三的部门是什么？"
python -m src.main "年假怎么计算？"
python -m src.main "张三上个月迟到几次？"
python -m src.main "研发部有哪些在研项目？"
python -m src.main "张三 2025 年绩效如何？"
python -m src.main "钱七符合晋升条件吗？"
python -m src.main "最近有什么事？"
```

## 测试

```bash
python -m pytest -q --cov=src --cov-report=term-missing
```

## 触发词示例

- `/enterprise-qa "张三的部门是什么？"`
- `/enterprise-qa "年假怎么算？"`
- `/enterprise-qa "王五符合 P5 晋升 P6 条件吗？"`
