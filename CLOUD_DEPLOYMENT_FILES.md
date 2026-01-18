# 📦 Файлы для деплоя в облако

*"Собрал все необходимые конфиги для прода!" — Эльф Джун*

## 🆕 Новые файлы для деплоя

### 📄 `Procfile`
**Для:** Heroku, Render (legacy)
```
worker: python bot.py
```
Указывает, как запустить бота. `worker` = фоновый процесс.

---

### 📄 `runtime.txt`
**Для:** Heroku, Render
```
python-3.11.0
```
Указывает версию Python для облака.

---

### 📄 `render.yaml`
**Для:** Render.com (Blueprint)
```yaml
services:
  - type: worker
    name: telegram-santa-bot
    env: python
    plan: free
    ...
```
Автоматическая конфигурация для Render. Можно использовать для одной кнопкой деплоя.

---

### 📄 `DEPLOYMENT_GUIDE.md`
**Для:** Вас! 📖

Подробная инструкция по деплою на:
- ✅ Render.com
- ✅ Railway.app  
- ✅ Fly.io

С решением проблем и пояснениями.

---

### 📄 `QUICK_DEPLOY.md`
**Для:** Быстрого старта! ⚡

5 минут до деплоя на Render.com. Кратко и по делу.

---

## 📝 Не забудьте!

### ✅ Перед деплоем:

1. **`.gitignore` правильный?**
   ```
   .env
   venv/
   santa_data.json
   ```

2. **Закоммитить изменения:**
   ```bash
   git add .
   git commit -m "Add cloud deployment configs"
   ```

3. **Запушить на GitHub:**
   ```bash
   git push origin main
   ```

### ✅ В облаке:

1. **Переменные окружения:**
   - `TELEGRAM_BOT_TOKEN`
   - `ADMIN_USER_ID`

2. **Команды запуска:**
   - Build: `pip install -r requirements.txt`
   - Start: `python bot.py`

---

## 🚀 Какой файл для какой платформы?

| Платформа | Нужные файлы |
|-----------|--------------|
| **Render.com** | `requirements.txt`, `Procfile`, `runtime.txt` |
| **Railway.app** | `requirements.txt` (все остальное автоматически) |
| **Fly.io** | `requirements.txt` + создаст `fly.toml` |
| **Heroku** | `requirements.txt`, `Procfile`, `runtime.txt` |

---

## 🎯 Быстрый старт

1. Читайте [QUICK_DEPLOY.md](QUICK_DEPLOY.md) - 5 минут до деплоя
2. Если проблемы → [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - полная инструкция
3. Радуйтесь боту 24/7! 🎉

---

*"Все файлы на месте! Готов к деплою! 💪" — Эльф Джун*
