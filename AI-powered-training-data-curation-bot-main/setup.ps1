<#
setup.ps1

Automated project setup for Windows PowerShell.

What this does:
- Creates a virtual environment at .\.venv if missing
- Uses the venv Python to upgrade pip and install dependencies from requirements.txt
- Installs the package in editable mode (creates the `tdb` console script)
- Installs Playwright browsers and a small spaCy model (en_core_web_sm)

Run in PowerShell from the project root:
  .\setup.ps1

Note: Running this script will execute pip installs which may take a while.
#>

Set-StrictMode -Version Latest

function Write-Info($msg) { Write-Host "[INFO]  $msg" -ForegroundColor Cyan }
function Write-Warn($msg) { Write-Host "[WARN]  $msg" -ForegroundColor Yellow }
function Write-Err($msg)  { Write-Host "[ERROR] $msg" -ForegroundColor Red }

try {
    $scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
    Set-Location -Path $scriptPath
    Write-Info "Project root: $scriptPath"

    $venvPath = Join-Path $scriptPath ".venv"
    $venvPython = Join-Path $venvPath "Scripts\python.exe"

    if (-Not (Test-Path $venvPath)) {
        Write-Info "Creating virtual environment at $venvPath"
        python -m venv $venvPath
    } else {
        Write-Info "Virtual environment already exists at $venvPath"
    }

    if (-Not (Test-Path $venvPython)) {
        Write-Warn "Could not find venv python at $venvPython. Ensure Python 3.9+ is on PATH and venv was created."
        Write-Warn "You can manually create with: python -m venv .venv"
        exit 1
    }

    Write-Info "Upgrading pip in the venv"
    & $venvPython -m pip install --upgrade pip

    Write-Info "Installing requirements (this may take several minutes)"
    & $venvPython -m pip install -r requirements.txt

    Write-Info "Installing package in editable mode (creates 'tdb' console script)"
    & $venvPython -m pip install -e .

    Write-Info "Installing Playwright browsers (Chromium, Firefox, WebKit)"
    & $venvPython -m playwright install chromium firefox webkit

    Write-Info "Downloading spaCy small English model (en_core_web_sm)"
    & $venvPython -m spacy download en_core_web_sm

    Write-Host "`nSetup complete." -ForegroundColor Green
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1) Activate the virtual environment in this PowerShell session:" -ForegroundColor Cyan
    Write-Host "       .\\.venv\\Scripts\\Activate.ps1" -ForegroundColor White
    Write-Host "  2) Create a .env file (copy .env.example and add your API keys)" -ForegroundColor Cyan
    Write-Host "       copy .env.example .env" -ForegroundColor White
    Write-Host "  3) Launch the dashboard:" -ForegroundColor Cyan
    Write-Host "       tdb dashboard --port 8501 --host 127.0.0.1" -ForegroundColor White
    Write-Host "     or (without installing):" -ForegroundColor Cyan
    Write-Host "       python -m training_data_bot.cli dashboard --port 8501 --host 127.0.0.1" -ForegroundColor White

    Write-Host "If you get an ExecutionPolicy error when activating the venv, run as admin:" -ForegroundColor Yellow
    Write-Host "  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor White

} catch {
    Write-Err "Setup failed: $($_.Exception.Message)"
    throw
}
