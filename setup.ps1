<#
  Setup FastAPI project: create venv, install deps, configure VS Code, and optionally run server.
  Save this file as setup.ps1 in the project root (the folder that contains 'app\' folder).
#>

$ErrorActionPreference = "Stop"

function Write-Line {
    param($m)
    Write-Host $m -ForegroundColor Cyan
}

Write-Line "Checking Python..."
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "Python not found in PATH. Install Python 3.9+ and ensure 'python' is in PATH." -ForegroundColor Red
    exit 1
}
$pyVersion = & python --version 2>&1
Write-Line "Found $pyVersion"

# Project root = folder where script lives
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $projectRoot

# Create virtual environment
if (-Not (Test-Path ".venv")) {
    Write-Line "Creating virtual environment (.venv)..."
    python -m venv .venv
} else {
    Write-Line ".venv already exists - reusing it."
}

# venv python path
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    Write-Host "Could not find venv python at $venvPython. Make sure venv was created." -ForegroundColor Red
    exit 1
}

Write-Line "Upgrading pip in venv..."
& $venvPython -m pip install --upgrade pip

# requirements.txt creation if missing
$reqFile = Join-Path $projectRoot "requirements.txt"
if (-Not (Test-Path $reqFile)) {
    Write-Line "Creating requirements.txt with defaults..."
    @"
fastapi>=0.95
uvicorn[standard]>=0.20
pandas>=2.0
python-multipart>=0.0.6
pydantic-settings>=2.4
pytest>=7.0
"@ | Out-File -FilePath $reqFile -Encoding utf8
} else {
    Write-Line "requirements.txt already exists - using it."
}

Write-Line "Installing dependencies into venv..."
& $venvPython -m pip install -r $reqFile

# Write VS Code settings
$vscodeDir = Join-Path $projectRoot ".vscode"
if (-Not (Test-Path $vscodeDir)) { New-Item -Path $vscodeDir -ItemType Directory | Out-Null }

$settings = @{
    "python.defaultInterpreterPath" = ".venv\\Scripts\\python.exe"
    "python.analysis.extraPaths" = @(".\\app")
    "python.analysis.typeCheckingMode" = "off"
    "python.linting.enabled" = $true
} | ConvertTo-Json -Depth 4

$settingsFile = Join-Path $vscodeDir "settings.json"
Write-Line "Writing .vscode/settings.json..."
$settings | Out-File -FilePath $settingsFile -Encoding utf8

# Create .env.example if missing
$envExample = Join-Path $projectRoot ".env.example"
if (-Not (Test-Path $envExample)) {
    Write-Line "Creating .env.example..."
    @"
APP_NAME=FastAPI ETL
APP_ENV=dev
MAX_UPLOAD_SIZE_MB=10
"@ | Out-File -FilePath $envExample -Encoding utf8
} else {
    Write-Line ".env.example already exists - skipping."
}

Write-Host ""
Write-Host "Setup complete." -ForegroundColor Green
Write-Host "Open this folder in VS Code. If prompted, select the interpreter: .venv\\Scripts\\python.exe" -ForegroundColor Yellow
Write-Host ""

$launch = Read-Host "Start server now? (y/N)"
if ($launch -match '^[Yy]') {
    Write-Line "Launching uvicorn (press Ctrl+C to stop)..."
    & $venvPython -m uvicorn app.main:app --reload
} else {
    Write-Host "To start server later:" -ForegroundColor Cyan
    Write-Host "  .\\.venv\\Scripts\\Activate" -ForegroundColor Cyan
    Write-Host "  uvicorn app.main:app --reload" -ForegroundColor Cyan
}
