Param(
    [switch]$RecreateVenv
)

$ErrorActionPreference = 'Stop'

# Create or reuse venv
if ($RecreateVenv -or -not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment..."
    py -3 -m venv .venv
}

$python = Join-Path ".venv" "Scripts/python.exe"

Write-Host "Upgrading pip..."
& $python -m pip install --upgrade pip | Out-Null

Write-Host "Installing dependencies..."
& $python -m pip install -r requirements.txt

Write-Host "Running tracker.py..."
& $python tracker.py

Write-Host "Outputs written to observations\"

