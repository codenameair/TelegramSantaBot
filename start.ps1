Write-Host "Zapusk bota Taynogo Santy..." -ForegroundColor Green

try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python nayden: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Python ne nayden! Ustanovite Python 3.8 ili vyshe." -ForegroundColor Red
    Write-Host "Skachat: https://www.python.org/downloads/" -ForegroundColor Yellow
    pause
    exit
}

if (-Not (Test-Path ".env")) {
    Write-Host "Fayl .env ne nayden!" -ForegroundColor Red
    Write-Host "Sozdayte fayl .env po primeru env.example" -ForegroundColor Yellow
    pause
    exit
}

# Udalyaem staroe venv esli ono suschestvuet
if (Test-Path "venv") {
    Write-Host "Udalyayu staroe virtualnoe okruzhenie..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force venv
}

Write-Host "Sozdayu novoe virtualnoe okruzhenie..." -ForegroundColor Yellow
python -m venv venv

# Proverka, chto venv sozdalsya
if (-Not (Test-Path "venv\Scripts\python.exe")) {
    Write-Host "Oshibka: Virtualnoe okruzhenie ne sozdano!" -ForegroundColor Red
    pause
    exit
}

Write-Host "Ustanavlivayu zavisimosti..." -ForegroundColor Yellow
& "$PSScriptRoot\venv\Scripts\python.exe" -m pip install -r requirements.txt

Write-Host ""
Write-Host "Zapuskayu bota..." -ForegroundColor Green
Write-Host "Dlya ostanovki nazhmite Ctrl+C" -ForegroundColor Yellow
Write-Host ""

& "$PSScriptRoot\venv\Scripts\python.exe" bot.py
