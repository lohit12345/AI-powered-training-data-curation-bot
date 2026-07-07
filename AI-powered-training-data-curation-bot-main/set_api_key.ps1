<#
set_api_key.ps1

Securely prompt for your OPENAI API key and write it to .env in project root.

Usage (from project root):
  .\set_api_key.ps1

This script will:
- prompt you to paste your OpenAI key (input hidden)
- write or replace the OPENAI_API_KEY entry in .env
#>

Set-StrictMode -Version Latest

$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -Path $scriptPath

if (-Not (Test-Path .\.venv)) {
    Write-Host "[WARN] Virtual environment not found. It's okay if you already ran setup." -ForegroundColor Yellow
}

Write-Host "Enter your OpenAI API key (it will be hidden):" -NoNewline
$secure = Read-Host -AsSecureString

if (-Not $secure) {
    Write-Host "`n[ERROR] No input provided. Aborting." -ForegroundColor Red
    exit 1
}

# Convert secure string to plain text in-memory
$ptr = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
$plain = [System.Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
[System.Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)

$envPath = Join-Path $scriptPath ".env"

if (-Not (Test-Path $envPath)) {
    "# Environment variables for Training Data Bot`n" | Out-File -FilePath $envPath -Encoding UTF8
}

# Read existing lines and replace or append OPENAI_API_KEY
$lines = Get-Content $envPath -ErrorAction SilentlyContinue
$updated = $false
for ($i = 0; $i -lt $lines.Length; $i++) {
    if ($lines[$i] -match '^\s*OPENAI_API_KEY\s*=') {
        $lines[$i] = "OPENAI_API_KEY=$plain"
        $updated = $true
        break
    }
}

if (-Not $updated) {
    $lines += "OPENAI_API_KEY=$plain"
}

$lines | Out-File -FilePath $envPath -Encoding UTF8

Write-Host "`n[INFO] OPENAI_API_KEY saved to .env. Keep this file secret." -ForegroundColor Green
Write-Host "You can now run the sample generator or use the dashboard." -ForegroundColor Cyan
