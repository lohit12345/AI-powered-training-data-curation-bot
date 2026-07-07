<#
run_sample.ps1

Helper to run the sample QA generation using the project's venv.

Usage (from project root):
  .\run_sample.ps1

It activates the venv (if present) and runs the CLI generate command.
#>

Set-StrictMode -Version Latest

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -Path $scriptPath

$venvPython = Join-Path $scriptPath ".venv\Scripts\python.exe"
if (-Not (Test-Path $venvPython)) {
    Write-Host "[ERROR] Could not find venv python at $venvPython. Run setup.ps1 first." -ForegroundColor Red
    exit 1
}

Write-Host "[INFO] Running sample generation using venv python: $venvPython" -ForegroundColor Cyan

& $venvPython -m training_data_bot.cli generate qa --input-file .\sample_data\machine_learning_basics.txt --output-file .\outputs\qa_results.jsonl --num-examples 20

Write-Host "[INFO] Sample run finished. Check outputs\qa_results.jsonl" -ForegroundColor Green
