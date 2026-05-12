# 企业问答 - Windows 初始化 SQLite（等价于 init_db.sh）
$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

$DbPath = Join-Path $ScriptDir "enterprise.db"
if (Test-Path $DbPath) { Remove-Item $DbPath -Force }

$sqlite = Get-Command sqlite3 -ErrorAction SilentlyContinue
if ($sqlite) {
    Get-Content (Join-Path $ScriptDir "schema.sql") -Raw -Encoding UTF8 | sqlite3 $DbPath
    Get-Content (Join-Path $ScriptDir "seed_data.sql") -Raw -Encoding UTF8 | sqlite3 $DbPath
} else {
    $pyFile = Join-Path $env:TEMP ("init-enterprise-db-{0}.py" -f [guid]::NewGuid().ToString("N"))
    @"
import sqlite3
from pathlib import Path
root = Path(r'$ScriptDir')
db = root / 'enterprise.db'
conn = sqlite3.connect(db)
conn.executescript((root / 'schema.sql').read_text(encoding='utf-8'))
conn.executescript((root / 'seed_data.sql').read_text(encoding='utf-8'))
conn.commit()
conn.close()
print('OK', db)
"@ | Set-Content -Path $pyFile -Encoding UTF8
    try {
        python $pyFile
    } finally {
        Remove-Item $pyFile -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "数据库已生成: enterprise.db"
