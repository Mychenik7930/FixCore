# 🔧 Настройка локального webhook для Telegram

## 📋 Обзор

Для работы Telegram webhook локально нужно создать публичный URL, доступный из интернета, так как Telegram не может достучаться до `127.0.0.1:8000`.

## 🚀 **Вариант 1: ngrok (рекомендуется)**

### **Шаг 1: Скачивание ngrok**
1. Перейдите на [ngrok.com](https://ngrok.com/)
2. Скачайте версию для Windows
3. Распакуйте `ngrok.exe` в папку проекта

### **Шаг 2: Запуск ngrok**
```bash
# В новой вкладке терминала
ngrok http 8000
```

### **Шаг 3: Настройка webhook**
После запуска вы получите URL вида:
```
Forwarding    https://abc123.ngrok.io -> http://localhost:8000
```

Используйте его для настройки webhook:
```bash
python manage.py setup_telegram_webhook --url https://abc123.ngrok.io/telegram/webhook/
```

## 🌐 **Вариант 2: localtunnel**

### **Шаг 1: Установка Node.js**
Скачайте и установите [Node.js](https://nodejs.org/)

### **Шаг 2: Установка localtunnel**
```bash
npm install -g localtunnel
```

### **Шаг 3: Запуск localtunnel**
```bash
# В новой вкладке терминала
lt --port 8000
```

### **Шаг 4: Настройка webhook**
Используйте полученный URL:
```bash
python manage.py setup_telegram_webhook --url https://abc123.loca.lt/telegram/webhook/
```

## 🌍 **Вариант 3: serveo**

### **Шаг 1: Запуск serveo**
```bash
# В новой вкладке терминала
ssh -R 80:localhost:8000 serveo.net
```

### **Шаг 2: Настройка webhook**
Используйте полученный URL:
```bash
python manage.py setup_telegram_webhook --url https://abc123.serveo.net/telegram/webhook/
```

## 🧪 **Тестирование локального webhook**

### **Проверка endpoint:**
```bash
python test_local_webhook.py
```

### **Что тестируется:**
- Доступность webhook endpoint
- Обработка callback данных
- Обновление статуса заявки

## 📱 **Полная настройка**

### **1. Запуск Django сервера:**
```bash
python manage.py runserver 0.0.0.0:8000
```

### **2. Запуск ngrok (в новой вкладке):**
```bash
ngrok http 8000
```

### **3. Настройка webhook:**
```bash
python manage.py setup_telegram_webhook --url https://abc123.ngrok.io/telegram/webhook/
```

### **4. Тестирование:**
1. Создайте заявку на сайте
2. Проверьте, что в Telegram пришло уведомление с кнопками
3. Нажмите на кнопку для изменения статуса
4. Проверьте обновление в базе данных

## 🔍 **Устранение неполадок**

### **Проблема: ngrok не запускается**
**Решение:**
- Убедитесь, что порт 8000 не занят
- Проверьте, что Django сервер запущен
- Попробуйте другой порт: `ngrok http 8001`

### **Проблема: Webhook не работает**
**Решение:**
1. Проверьте, что ngrok запущен и показывает URL
2. Убедитесь, что Django сервер работает
3. Проверьте логи Django на наличие ошибок
4. Убедитесь, что URL webhook корректный

### **Проблема: Telegram не может достучаться**
**Решение:**
- Убедитесь, что используется HTTPS URL от ngrok
- Проверьте, что ngrok показывает "Forwarding" статус
- Попробуйте перезапустить ngrok

## 📊 **Мониторинг**

### **ngrok веб-интерфейс:**
После запуска ngrok откройте в браузере:
```
http://localhost:4040
```

Здесь вы увидите:
- Все HTTP запросы
- Статус туннеля
- Логи переадресации

### **Django логи:**
```bash
# В терминале с Django сервером
tail -f fixcore.log
```

## 🎯 **Готово!**

После настройки:
- ✅ **Webhook работает** локально
- ✅ **Telegram может** отправлять callback'и
- ✅ **Статусы заявок** обновляются автоматически
- ✅ **Кнопки управления** работают корректно

**Теперь вы можете управлять заявками прямо из Telegram!** 🎉
