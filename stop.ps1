$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$pidFile = Join-Path $root "run\server.pid"

if (-not (Test-Path $pidFile)) {
  Write-Host "No PID file found."
  exit 0
}

$targetPid = (Get-Content $pidFile -Raw).Trim()
if ($targetPid) {
  Stop-Process -Id ([int]$targetPid) -ErrorAction SilentlyContinue
}
Remove-Item $pidFile -Force -ErrorAction SilentlyContinue
Write-Host "Stopped."
