#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILL="$ROOT/.claude/skills/enterprise-qa"
DATA="$ROOT/enterprise-qa-data"

python -m pip install -r "$SKILL/requirements.txt"
(cd "$DATA" && bash ./init_db.sh)

echo ""
echo "完成。示例："
echo "  \"$ROOT/scripts/run-enterprise-qa.sh\" \"张三的部门是什么？\""
echo ""
echo "可选 export："
echo "  export ENTERPRISE_QA_DB_PATH=\"$DATA/enterprise.db\""
echo "  export ENTERPRISE_QA_KB_PATH=\"$DATA/knowledge\""
