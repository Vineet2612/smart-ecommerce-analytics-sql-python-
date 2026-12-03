# Fresh per-run folders avoid permissions left by a different Windows identity.
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$python = Join-Path $project ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Project Python environment is missing. Follow README setup first."
}
$run = [guid]::NewGuid().ToString("N")
$testDir = Join-Path ([System.IO.Path]::GetTempPath()) "shop-tests-$run"
$cacheDir = Join-Path ([System.IO.Path]::GetTempPath()) "shop-cache-$run"
Push-Location $project
try {
    & $python -m pytest -q --basetemp $testDir -o "cache_dir=$cacheDir" @args
    $result = $LASTEXITCODE
} finally {
    Pop-Location
}
exit $result
