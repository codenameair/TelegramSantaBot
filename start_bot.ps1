# Скрипт для запуска бота Тайного Санты
# Для Windows PowerShell

Write-Host "🎅 Запуск бота Тайного Санты... 🎄" -ForegroundColor Green

# Проверка наличия Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python найден: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python не найден! Установите Python 3.8 или выше." -ForegroundColor Red
    Write-Host "Скачать: https://www.python.org/downloads/" -ForegroundColor Yellow
    pause
    exit
}

# Проверка наличия .env файла
if (-Not (Test-Path ".env")) {
    Write-Host "❌ Файл .env не найден!" -ForegroundColor Red
    Write-Host "Пожалуйста, создайте файл .env по примеру env.example" -ForegroundColor Yellow
    Write-Host "и добавьте туда токен вашего бота." -ForegroundColor Yellow
    pause
    exit
}

# Проверка наличия виртуального окружения
if (-Not (Test-Path "venv")) {
    Write-Host "📦 Создаю виртуальное окружение..." -ForegroundColor Yellow
    python -m venv venv
}

# Активация виртуального окружения
Write-Host "🔧 Активирую виртуальное окружение..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Установка зависимостей
Write-Host "📥 Устанавливаю зависимости..." -ForegroundColor Yellow
pip install -r requirements.txt

# Запуск бота
Write-Host ""
Write-Host "🚀 Запускаю бота..." -ForegroundColor Green
Write-Host "Для остановки нажмите Ctrl+C" -ForegroundColor Yellow
Write-Host ""

python bot.py

# Деактивация виртуального окружения при завершении
deactivate
