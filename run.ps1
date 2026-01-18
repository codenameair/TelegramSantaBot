Write-Host "Zapusk bota..." -ForegroundColor Green

# Proverka Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "Python ne nayden!" -ForegroundColor Red
    pause
    exit
}

# Proverka .env
if (-Not (Test-Path ".env")) {
    Write-Host "Sozdayu .env iz env.example..." -ForegroundColor Yellow
    Copy-Item env.example .env
}

# Ustanovka zavisimostey
Write-Host "Ustanavlivayu zavisimosti..." -ForegroundColor Yellow
python -m pip install python-telegram-bot==21.0 python-dotenv==1.0.1

# Zapusk
Write-Host ""
Write-Host "Zapusk bota! Ctrl+C dlya ostanovki" -ForegroundColor Green
Write-Host ""
python bot.py
