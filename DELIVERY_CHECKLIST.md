# Enterprise QA 交付核对清单

本清单对应 `enterprise-qa-exam.md` 第七部分要求，可用于提交前最终核对。

## 0) 提交与阅读顺序（给阅卷 / AI）

- **首读** 仓库根目录 [`README.md`](README.md)：说明本题作答范围、Git 与 Zip 双轨提交、快速复现命令。
- **题干** [`enterprise-qa-exam.md`](enterprise-qa-exam.md)；**本清单**用于逐项勾选第七节交付物。

## 1) Skill 可执行

- 位置：`.claude/skills/enterprise-qa/`（符合题干「Claude Code Skill」目录约定）
- **本实现为可独立运行的 Python Skill**：在 Skill 目录执行 `python -m src.main "<问题>"`。
- **一键脚本（推荐，仓库根目录 `interview-exam/` 下）**：
  - 首次：`powershell -ExecutionPolicy Bypass -File scripts/setup.ps1`（装依赖 + 生成 `enterprise.db`）
  - 提问：`powershell -ExecutionPolicy Bypass -File scripts/run-enterprise-qa.ps1 "张三的部门是什么？"`
  - macOS/Linux：等价使用 `scripts/setup.sh` 与 `scripts/run-enterprise-qa.sh`
- **Claude Code**：项目内已提供 `.claude/commands/enterprise-qa.md`（斜杠 `/enterprise-qa` 会指示在终端执行上述脚本）；Skill 本体仍在 `.claude/skills/enterprise-qa/`。
- **OpenClaw**：见 `extensions/enterprise-qa/README.md`（用脚本子进程对接即可）。
- 说明文档：`.claude/skills/enterprise-qa/SKILL.md`

## 2) 测试数据库文件

- 应随提交提供：`enterprise-qa-data/enterprise.db`（或由评审方用下方脚本本地生成）
- 若仓库中未包含二进制 `enterprise.db`，可在一行内生成：

  `python -c "import sqlite3, pathlib; r=pathlib.Path('enterprise-qa-data'); db=r/'enterprise.db'; db.unlink(missing_ok=True); c=sqlite3.connect(db); c.executescript((r/'schema.sql').read_text(encoding='utf-8')); c.executescript((r/'seed_data.sql').read_text(encoding='utf-8')); c.commit()"`

- 构建来源：`enterprise-qa-data/schema.sql` + `enterprise-qa-data/seed_data.sql`

## 3) 知识库文件

- 已提供目录：`enterprise-qa-data/knowledge/`

## 4) 使用说明（触发词、安装方式）

- **一键安装**：见 §1（`scripts/setup.ps1` / `setup.sh`）；或手动：
- 安装依赖：`python -m pip install -r .claude/skills/enterprise-qa/requirements.txt`
- 触发词示例（可在面试演示时展示）：
  - `/enterprise-qa "张三的部门是什么？"`
  - `/qa "年假怎么算？"`
  - `@enterprise "王五符合晋升条件吗？"`

## 5) 测试用例运行方式

- 进入目录：`.claude/skills/enterprise-qa/`
- 运行命令：`python -m pytest -q --cov=src --cov-report=term-missing`

## 6) 依赖清单

- 已提供：`.claude/skills/enterprise-qa/requirements.txt`

## 7) 配置/环境变量说明

- 环境变量：
  - `ENTERPRISE_QA_DB_PATH`
  - `ENTERPRISE_QA_KB_PATH`
- 配置文件示例：`.claude/skills/enterprise-qa/config.yaml.example`

## 8) 建议打包内容

- **可选自动生成 zip**：在仓库根目录执行 `powershell -ExecutionPolicy Bypass -File scripts/package-submission.ps1`，产物在 `dist/enterprise-qa-submit-*.zip`（已排除 `.pytest_cache` 等）；**zip 根目录含 `README.md`**，与 Git 仓库同为「作答说明」入口。
- **提交方式**：GitHub 仓库 与 `dist/*.zip` **可保留两者**（阅卷任选其一即可复现）。
- 手动打包时包含：`.claude/skills/enterprise-qa/`（打包前删除或勿包含 `.pytest_cache/`、本地 `__pycache__/`）
- `enterprise-qa-data/enterprise.db`
- `enterprise-qa-data/knowledge/`
- `enterprise-qa-data/schema.sql`
- `enterprise-qa-data/seed_data.sql`
- `enterprise-qa-data/init_db.ps1`（Windows 一键建库，与 `init_db.sh` 等价）
- `scripts/`（`setup`/`run`/`package` 脚本）
- `.claude/commands/`（Claude Code 斜杠命令说明）
- `extensions/enterprise-qa/README.md`（OpenClaw 对接说明）
- `README.md`（**给阅卷/AI 的首读说明**：范围、双轨提交、快速复现）
- `enterprise-qa-exam.md`（可选：便于阅卷对照题干）
- `DELIVERY_CHECKLIST.md`

## 9) 题干能力对齐说明（当前版本，已与此前缺口修复对齐）

以下内容对应此前自查中列出的缺口，**现已实现**并已加入自动化回归（节选）：

| 题干/示例能力 | 实现要点 |
|----------------|----------|
| 「张三上个月迟到几次？」（相对「当前日期」） | 基准日 `2026-03-27`，「上个月」解析为 `2026-02`，考勤按 `YYYY-MM-%` 参数化查询。 |
| 「研发部有哪些在研项目？」（部门 ∩ active） | `projects + project_members + employees`，按部门与 `active` 去重列出。 |
| 「张三 2025 年绩效如何？」 | `performance_reviews`，按季度输出 KPI/等级及全年平均 KPI。 |
| 「钱七符合晋升条件吗？」（不强制问句中出现 P5/P6） | 意图：含「晋升」且命中已知姓名 → HYBRID，仍按 `promotion_rules` §P5→P6 与 DB 事实做表格式对比（路径与 T07 一致）。 |
| 异常与连接类失败 | `answer()` 外层统一捕获异常，返回友好文案（SQLite 仍为本地文件场景）。 |
| 上级展示与 `manager_id` | 「上级是谁」仅回答上级**姓名**，来源标注为 `manager_name`，不输出员工/经理 ID。 |
| 「最近有什么事？」（T10） | 不再仅追问澄清：自动汇总「当前在研项目（DB active）」+「会议纪要摘录（KB 检索）」，并带来源。 |
| 晋升混合回答（T07 等） | 条件对比表后附 **「建议：…」** 收尾句，风格对齐题干 4.3 示例。 |

**可选后续增强（非题干必过）：**

| 条目 | 说明 |
|------|------|
| 「我们团队」指代消解 | 未绑定到具体部门/员工时，汇总仍为**全公司**在研 + 公开纪要；若需「仅本团队」可再接入部门上下文或多轮澄清。 |
| 「最近」时间窗 | 会议与项目为**当前知识库与 DB 快照**下的「近期」结果，未按自然语言再掐头去尾过滤日期字段。 |

**测试命令**（同上）：在项目根目录的 Skill 路径下执行后，覆盖率报告见终端输出（当前套件约数十条用例，`src` 覆盖率以本地 `pytest-cov` 为准）。
