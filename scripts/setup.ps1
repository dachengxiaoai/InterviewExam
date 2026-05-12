# 一键准备环境：依赖 + 数据库（Windows）
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$SkillDir = Join-Path $RepoRoot ".claude\skills\enterprise-qa"
$DataDir = Join-Path $RepoRoot "enterprise-qa-data"

Write-Host "==> pip install ..."
python -m pip install -r (Join-Path $SkillDir "requirements.txt")

Write-Host "==> 初始化数据库 ..."
& (Join-Path $DataDir "init_db.ps1")

Write-Host ""
Write-Host "完成。可选用以下方式提问："
Write-Host "  cd `"$RepoRoot`""
Write-Host "  .\scripts\run-enterprise-qa.ps1 `"张三的部门是什么？`""
Write-Host ""
Write-Host "可选：在本次会话永久设置（用户级）："
$db = Join-Path $DataDir "enterprise.db"
$kb = Join-Path $DataDir "knowledge"
Write-Host "  setx ENTERPRISE_QA_DB_PATH `"$db`""
Write-Host "  setx ENTERPRISE_QA_KB_PATH `"$kb`""
