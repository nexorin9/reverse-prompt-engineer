# Reverse Prompt Engineer - Initialization Script (Windows)

Write-Host "Initializing Reverse Prompt Engineer..." -ForegroundColor Cyan

# Check if Python is installed
$pythonExe = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonExe) {
    Write-Host "Error: Python is not installed" -ForegroundColor Red
    exit 1
}

Write-Host "Python version:" -ForegroundColor Yellow
python --version

# Change to script directory
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptPath

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..."
.\venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Install development dependencies
Write-Host "Installing development dependencies..." -ForegroundColor Yellow
pip install pytest black mypy

Write-Host ""
Write-Host "Initialization complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To use the project:" -ForegroundColor White
Write-Host "  .\venv\Scripts\Activate.ps1"
Write-Host "  python -m src.cli.main --output '{\"test\": \"value\"}'"
