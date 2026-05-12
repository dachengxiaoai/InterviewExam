# OpenClaw（或任意宿主）对接说明

本题实现为 **Python CLI**，仓库路径：`.claude/skills/enterprise-qa/`。OpenClaw 常见扩展格式为独立包，本题**不附带**可直接安装的 OpenClaw 插件二进制；推荐在下面两种方式里选其一。

## 方式 A：宿主内配置「自定义工具」执行脚本

在项目根目录（与 `enterprise-qa-data/` 同级）：

- **Windows**：`powershell -ExecutionPolicy Bypass -File scripts/run-enterprise-qa.ps1 "<问题>"`
- **Unix**：`bash scripts/run-enterprise-qa.sh "<问题>"`

环境变量可选（不传则脚本默认指向仓库内 `enterprise-qa-data/enterprise.db` 与 `knowledge/`）：

- `ENTERPRISE_QA_DB_PATH`
- `ENTERPRISE_QA_KB_PATH`

首次使用：`scripts/setup.ps1`（Windows）或 `scripts/setup.sh`（Unix）。

## 方式 B：自行封装 Extension

将你的 OpenClaw 扩展实现为对上述命令的 **thin wrapper**（子进程、`stdio` JSON-RPC 均可），并保持与题干一致的「可配置数据源路径」「参数化 SQL」等行为。
