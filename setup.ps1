# Development Setup Script
# Run from the family-dashboard directory

Write-Host "[*] Family Dashboard Setup" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "[*] Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($pythonVersion -match "Python 3\.(1[1-9]|[2-9]\d)") {
    Write-Host "[OK] $pythonVersion" -ForegroundColor Green
}
else {
    Write-Host "[ERROR] Python 3.11+ required. Found: $pythonVersion" -ForegroundColor Red
    exit 1
}

# Check if retirement-calculator exists
Write-Host ""
Write-Host "[*] Checking for retirement-calculator..." -ForegroundColor Yellow
if (Test-Path "..\retirement-calculator") {
    Write-Host "[OK] Found retirement-calculator" -ForegroundColor Green
}
else {
    Write-Host "[ERROR] retirement-calculator not found in ../retirement-calculator" -ForegroundColor Red
    Write-Host "[ERROR] Please clone or move retirement-calculator to the parent directory" -ForegroundColor Red
    exit 1
}

# Install retirement-calculator as editable package
Write-Host ""
Write-Host "[*] Installing retirement-calculator..." -ForegroundColor Yellow
Push-Location ..\retirement-calculator
pip install -e . | Out-Null
Pop-Location
Write-Host "[OK] Retirement calculator installed" -ForegroundColor Green

# Install dashboard dependencies
Write-Host ""
Write-Host "[*] Installing dashboard dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt | Out-Null
Write-Host "[OK] Dependencies installed" -ForegroundColor Green

# Create .env file if it doesn't exist
Write-Host ""
Write-Host "[*] Setting up environment..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "[OK] Created .env file (please edit with your settings)" -ForegroundColor Green
}
else {
    Write-Host "[INFO] .env file already exists" -ForegroundColor Blue
}

# Generate a secure secret key
Write-Host ""
Write-Host "[*] Generated SECRET_KEY (add to .env):" -ForegroundColor Yellow
$secretKey = python -c "import secrets; print(secrets.token_urlsafe(32))"
Write-Host $secretKey -ForegroundColor Cyan

Write-Host ""
Write-Host "[OK] Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env with your SECRET_KEY (shown above)" -ForegroundColor White
Write-Host "2. Run: uvicorn app.main:app --reload --port 8080" -ForegroundColor White
Write-Host "3. Open: http://localhost:8080" -ForegroundColor White
Write-Host ""
