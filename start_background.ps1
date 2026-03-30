$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$venv = Join-Path $root ".venv"
$python = Join-Path $venv "Scripts\python.exe"
$runDir = Join-Path $root "run"
$pidFile = Join-Path $runDir "server.pid"

if (-not (Test-Path $python)) {
  py -3 -m venv $venv
}

New-Item -ItemType Directory -Force -Path $runDir | Out-Null
$proc = Start-Process -FilePath $python -ArgumentList (Join-Path $root "app.py") -WorkingDirectory $root -PassThru
$proc.Id | Set-Content -Path $pidFile -Encoding utf8
Write-Host "Started PID $($proc.Id). Open http://127.0.0.1:8765"
