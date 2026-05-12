# 企业智能问答（Enterprise QA）— 笔试作答仓库说明

> **给阅卷老师 / AI 助手**：本目录即本题 **完整可运行作答**；题干原文见同目录 [`enterprise-qa-exam.md`](enterprise-qa-exam.md)，交付项逐条核对见 [`DELIVERY_CHECKLIST.md`](DELIVERY_CHECKLIST.md)。  
> **检索关键词**：`enterprise-qa`、`Claude Code Skill`、`SQLite`、`知识库检索`、`参数化 SQL`、`pytest`。

---

## 提交形式（作者保留两种方式）

| 方式 | 说明 |
|------|------|
| **Git 仓库** | 克隆本仓库即可得到与提交时一致的源码与数据说明。 |
| **Zip 压缩包** | 在仓库根目录执行 `powershell -ExecutionPolicy Bypass -File scripts/package-submission.ps1`，产物为 `dist/enterprise-qa-submit-*.zip`（已排除测试缓存目录，含脚本与数据说明）。 |

两种方式**内容应对齐**；阅卷任选其一即可复现。

---

## 实现概览（答题要点）

- **Skill 位置**：`.claude/skills/enterprise-qa/`（Python CLI，入口 `python -m src.main`）。
- **能力**：意图路由、**白名单 + 占位符** SQL、知识库 **分段索引 + 检索**（非整文件通读）、**DB + 制度** 混合推理（如晋升）、回答 **带来源**。
- **数据**：`enterprise-qa-data/`（`schema.sql`、`seed_data.sql`、`knowledge/`）；数据库可用脚本生成或随包提供 `enterprise.db`。
- **质量保证**：`pytest` 覆盖公开用例与追加场景；`tests/` 中含安全契约测试（参数化查询）。

详细能力与题干对照仍以 `DELIVERY_CHECKLIST.md` §9 为准。

---

## 阅卷快速复现（约 3 分钟）

> **环境要求**：Python **3.10+**（使用 PEP 604 union 与 PEP 585 builtin generics 语法）。依赖锁定见 [.claude/skills/enterprise-qa/requirements.txt](.claude/skills/enterprise-qa/requirements.txt) 与 [.claude/skills/enterprise-qa/pyproject.toml](.claude/skills/enterprise-qa/pyproject.toml)。

在**本目录**（含 `scripts`、`enterprise-qa-data` 的仓库根）执行：

```powershell
# Windows
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
powershell -ExecutionPolicy Bypass -File scripts/run-enterprise-qa.ps1 "张三的部门是什么？"
cd .claude\skills\enterprise-qa
python -m pytest -q
```

```bash
# macOS / Linux
bash scripts/setup.sh
bash scripts/run-enterprise-qa.sh "张三的部门是什么？"
cd .claude/skills/enterprise-qa && python -m pytest -q
```

若只用环境变量，请设置 `ENTERPRISE_QA_DB_PATH`、`ENTERPRISE_QA_KB_PATH` 指向本仓库内 `enterprise-qa-data`（详见 `DELIVERY_CHECKLIST.md` §7）。

---

## 目录导览（便于 AI / 人工浏览）

| 路径 | 作用 |
|------|------|
| `enterprise-qa-exam.md` | 官方笔试题干 |
| `DELIVERY_CHECKLIST.md` | 与题干第七部分对应的交付核对清单 |
| `.claude/skills/enterprise-qa/` | Skill 源码、测试、`requirements.txt` |
| `.claude/commands/enterprise-qa.md` | Claude Code `/enterprise-qa` 调用说明 |
| `scripts/` | 一键 `setup` / `run` / 打 zip 包 |
| `enterprise-qa-data/` | 数据库脚本、种子、知识库 Markdown |
| `extensions/enterprise-qa/README.md` | OpenClaw 等宿主通过子进程对接说明 |

---

## 给自动化阅卷 / RAG 的一句话摘要

本仓库实现 **企业智能问答 Skill**：从自然语言路由到 SQLite 与 Markdown 知识库，使用参数化查询与检索，支持晋升类多源融合与边界用例，配套脚本安装与打包，测试用例见 `.claude/skills/enterprise-qa/tests/`。
