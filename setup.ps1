$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot
$PyScript = Join-Path $RepoRoot "scripts\bootstrap.py"

$PyBin = Get-Command python -ErrorAction SilentlyContinue
if (-not $PyBin) { $PyBin = Get-Command python3 -ErrorAction SilentlyContinue }
if (-not $PyBin) {
    Write-Host "Error: Python 3 is required to run bootstrap.py." -ForegroundColor Red
    exit 1
}

& $PyBin.Source $PyScript @args
exit $LASTEXITCODE
