# 生成提交用 zip（排除 .pytest_cache / __pycache__）
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$OutDir = Join-Path $RepoRoot "dist"
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$ZipName = Join-Path $OutDir ("enterprise-qa-submit-{0}.zip" -f (Get-Date -Format "yyyyMMdd-HHmm"))
$staging = Join-Path $OutDir ("staging-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $staging | Out-Null

foreach ($f in @("README.md", "enterprise-qa-exam.md", "DELIVERY_CHECKLIST.md")) {
    $p = Join-Path $RepoRoot $f
    if (Test-Path $p) { Copy-Item $p $staging -Force }
}

Copy-Item (Join-Path $RepoRoot "enterprise-qa-data") (Join-Path $staging "enterprise-qa-data") -Recurse -Force

$destClaude = Join-Path $staging ".claude"
New-Item -ItemType Directory -Force -Path $destClaude | Out-Null
if (Test-Path (Join-Path $RepoRoot ".claude\commands")) {
    Copy-Item (Join-Path $RepoRoot ".claude\commands") (Join-Path $destClaude "commands") -Recurse -Force
}

$srcSkill = Join-Path $RepoRoot ".claude\skills\enterprise-qa"
$dstSkill = Join-Path $destClaude "skills\enterprise-qa"
New-Item -ItemType Directory -Force -Path $dstSkill | Out-Null
robocopy $srcSkill $dstSkill /E /XD .pytest_cache __pycache__ /XF .coverage /NFL /NDL /NJH /NJS | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy failed: $LASTEXITCODE" }

if (Test-Path (Join-Path $RepoRoot "scripts")) {
    Copy-Item (Join-Path $RepoRoot "scripts") (Join-Path $staging "scripts") -Recurse -Force
}
if (Test-Path (Join-Path $RepoRoot "extensions")) {
    Copy-Item (Join-Path $RepoRoot "extensions") (Join-Path $staging "extensions") -Recurse -Force
}

$db = Join-Path $staging "enterprise-qa-data\enterprise.db"
if (-not (Test-Path $db)) {
    & (Join-Path $staging "enterprise-qa-data\init_db.ps1")
}

Compress-Archive -Path (Join-Path $staging "*") -DestinationPath $ZipName -Force

# 解压句柄释放后再删 staging（避免偶发文件占用）
[GC]::Collect()
Start-Sleep -Milliseconds 400
for ($i = 0; $i -lt 3; $i++) {
    try {
        Remove-Item -LiteralPath $staging -Recurse -Force -ErrorAction Stop
        break
    } catch {
        Start-Sleep -Milliseconds 600
    }
}
if (Test-Path $staging) {
    Write-Warning "临时目录未完全删除，可手动删除: $staging"
}

Write-Host "已生成: $ZipName"
