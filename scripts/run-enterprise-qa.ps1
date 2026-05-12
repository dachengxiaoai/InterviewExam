param(
    [Parameter(Mandatory = $true, Position = 0, ValueFromRemainingArguments = $true)]
    [string[]]$QueryWords
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$SkillDir = Join-Path $RepoRoot ".claude\skills\enterprise-qa"
$DataDir = Join-Path $RepoRoot "enterprise-qa-data"

$env:PYTHONUTF8 = "1"
if (-not $env:ENTERPRISE_QA_DB_PATH) {
    $env:ENTERPRISE_QA_DB_PATH = (Join-Path $DataDir "enterprise.db")
}
if (-not $env:ENTERPRISE_QA_KB_PATH) {
    $env:ENTERPRISE_QA_KB_PATH = (Join-Path $DataDir "knowledge")
}

if (-not (Test-Path $env:ENTERPRISE_QA_DB_PATH)) {
    Write-Host "未找到数据库，正在执行 enterprise-qa-data\init_db.ps1 ..."
    & (Join-Path $DataDir "init_db.ps1")
}

$query = ($QueryWords -join " ").Trim()
if (-not $query) {
    Write-Error "请传入问题文本，例如：.\scripts\run-enterprise-qa.ps1 张三的部门是什么？"
}

Push-Location $SkillDir
try {
    # 保证含空格的中文整句作为单参数传入 Python
    $pyArgs = @("-m", "src.main", $query)
    & python @pyArgs
    if ($LASTEXITCODE -ne 0 -and $null -ne $LASTEXITCODE) { exit $LASTEXITCODE }
} finally {
    Pop-Location
}
