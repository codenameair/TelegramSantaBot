# 🚀 Быстрый деплой на Render.com

*"5 минут до деплоя в прод! Погнали! 🏃‍♂️" — Эльф Джун*

## ⚡ За 5 минут

### 1️⃣ Подготовка (1 мин)

```bash
# В PowerShell в папке проекта
git add .
git commit -m "Deploy to production"
git push origin main
```

Если еще нет GitHub репозитория:
```bash
# Создайте репозиторий на github.com, затем:
git remote add origin https://github.com/ваш_username/название_репо.git
git branch -M main
git push -u origin main
```

### 2️⃣ Регистрация (1 мин)

1. Зайдите на [render.com](https://render.com)
2. Нажмите **Sign Up** → авторизуйтесь через GitHub
3. Готово! ✅

### 3️⃣ Создание сервиса (2 мин)

1. Нажмите **New +** → **Background Worker** (или **Web Service**)
2. Найдите ваш репозиторий → **Connect**
3. Настройки:
   - **Name:** любое имя
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python bot.py`
   - **Instance Type:** FREE

💡 **Background Worker** - лучше для ботов, **Web Service** - тоже работает.

### 4️⃣ Переменные окружения (1 мин)

В разделе **Environment Variables** добавьте:

```
TELEGRAM_BOT_TOKEN = ваш_токен_от_BotFather
ADMIN_USER_ID = ваш_telegram_id
```

💡 Узнать свой Telegram ID: [@userinfobot](https://t.me/userinfobot)

### 5️⃣ Деплой! (автоматически)

1. Нажмите **Create Web Service**
2. Ждём зеленый статус **Live** (1-2 мин)
3. 🎉 **Готово! Бот в проде!**

## ✅ Проверка

1. Откройте Telegram
2. Напишите боту `/start`
3. Бот отвечает? **Деплой успешен! 🚀**

---

## 🔄 Обновление бота

После изменения кода:

```bash
git add .
git commit -m "Update bot"
git push
```

Render **автоматически** задеплоит изменения! 🎉

---

## 📊 Мониторинг

**Логи:** Dashboard → ваш сервис → **Logs**

Там вы увидите:
```
🧝‍♂️ Эльф Джун запущен! 🎄
Junior Developer готов к работе!
```

---

## ⚠️ Важно знать

### Бот засыпает после 15 минут

На Free Plan сервисы засыпают после неактивности.

**Это нормально!** Для Telegram ботов:
- Бот проснётся при следующем сообщении
- Задержка 1-2 секунды
- Все данные сохраняются

### Данные теряются при редеплое

Файл `santa_data.json` **эфемерный** (временный).

**Что это значит:**
- При обновлении кода → редеплой → данные теряются
- Нужно начать игру заново

**Решение для продакшна:**
- Использовать БД (PostgreSQL)
- См. полную инструкцию: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

---

## 🆘 Проблемы?

### Бот не запускается

1. Проверьте логи: Dashboard → Logs
2. Убедитесь, что `TELEGRAM_BOT_TOKEN` правильный
3. Проверьте, что `requirements.txt` на месте

### "Token not found"

Проверьте переменные окружения:
- Dashboard → Settings → Environment Variables
- Токен должен быть **без кавычек и пробелов**

### Другие проблемы

📖 Полная инструкция: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

---

*"Первый деплой прошел успешно! Я СМОГ!!! 🎉" — Эльф Джун*
