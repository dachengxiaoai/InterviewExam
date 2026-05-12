#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SKILL="$ROOT/.claude/skills/enterprise-qa"
DATA="$ROOT/enterprise-qa-data"

export PYTHONUTF8="${PYTHONUTF8:-1}"
export ENTERPRISE_QA_DB_PATH="${ENTERPRISE_QA_DB_PATH:-$DATA/enterprise.db}"
export ENTERPRISE_QA_KB_PATH="${ENTERPRISE_QA_KB_PATH:-$DATA/knowledge}"

if [[ ! -f "$ENTERPRISE_QA_DB_PATH" ]]; then
  echo "数据库不存在，正在运行 init_db.sh ..."
  (cd "$DATA" && bash ./init_db.sh)
fi

cd "$SKILL"
exec python -m src.main "$*"
