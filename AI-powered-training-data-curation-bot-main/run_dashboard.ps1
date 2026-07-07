<#
run_dashboard.ps1

Quick helper to launch the Streamlit dashboard using the project's virtual environment.

Usage (from project root):
    .\run_dashboard.ps1            # uses defaults (port 8501, host 127.0.0.1)
    .\run_dashboard.ps1 -Port 8502 -ListenHost 0.0.0.0 -Debug

This script calls the venv Python to run the Typer CLI dashboard command
so you don't need to manually activate the venv first.
#>

param(
    [int]$Port = 8501,
    [string]$ListenHost = "127.0.0.1",
    [switch]$Debug
)

Set-StrictMode -Version Latest

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -Path $scriptPath

$venvPath = Join-Path $scriptPath ".venv"
$venvPython = Join-Path $venvPath "Scripts\python.exe"

if (-Not (Test-Path $venvPython)) {
    Write-Host "[ERROR] Virtual environment not found at $venvPath." -ForegroundColor Red
    Write-Host "Run .\setup.ps1 first to create and install dependencies." -ForegroundColor Yellow
    exit 1
}

if (-Not (Test-Path (Join-Path $scriptPath ".env"))) {
    Write-Host "[WARN] No .env file found. Copying .env.example to .env (please edit and add API keys)." -ForegroundColor Yellow
    if (Test-Path (Join-Path $scriptPath ".env.example")) {
        Copy-Item -Path .env.example -Destination .env -Force
        Write-Host "[INFO] Created .env from .env.example. Edit .env to add your API keys." -ForegroundColor Cyan
    } else {
        Write-Host "[WARN] .env.example not found; please create a .env with required API keys before running." -ForegroundColor Yellow
    }
}

Write-Host "[INFO] Using venv python: $venvPython" -ForegroundColor Cyan

$cliArgs = @("-m", "training_data_bot.cli", "dashboard", "--port", $Port.ToString(), "--host", $ListenHost)
if ($Debug) { $cliArgs += "--debug" }

Write-Host "[INFO] Launching dashboard at http://$ListenHost`:$Port" -ForegroundColor Green
Write-Host "[INFO] Running: $venvPython $($cliArgs -join ' ')" -ForegroundColor DarkCyan

& $venvPython @cliArgs
