#!/usr/bin/env python
"""
Скрипт для тестирования локального webhook
Запустите: python test_local_webhook.py
"""

import requests
import json

def test_local_webhook():
    """Тестирует локальный webhook endpoint"""
    
    webhook_url = "http://127.0.0.1:8000/telegram/webhook/"
    
    # Тестовые данные callback query
    test_data = {
        "callback_query": {
            "id": "123456789",
            "from": {
                "id": 983773282,  # Ваш admin_chat_id
                "is_bot": False,
                "first_name": "Admin",
                "username": "admin"
            },
            "message": {
                "message_id": 123,
                "from": {
                    "id": 123456789,
                    "is_bot": True,
                    "first_name": "FixCore Bot",
                    "username": "fixcore_bot"
                },
                "chat": {
                    "id": 983773282,  # Ваш admin_chat_id
                    "first_name": "Admin",
                    "username": "admin",
                    "type": "private"
                },
                "date": 1693734000,
                "text": "Test message"
            },
            "chat_instance": "123456789",
            "data": "complete_2"  # Тестируем изменение статуса заявки #2
        }
    }
    
    print(f"🔧 Тестирование локального webhook...")
    print(f"📡 URL: {webhook_url}")
    print(f"📤 Отправка тестовых данных...")
    
    try:
        # Отправляем POST запрос
        response = requests.post(
            webhook_url,
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        print(f"📊 Статус ответа: {response.status_code}")
        print(f"📝 Текст ответа: {response.text}")
        
        if response.status_code == 200:
            print("✅ Webhook работает корректно!")
            print("🎯 Теперь можно настроить Telegram webhook")
        else:
            print("❌ Webhook вернул ошибку")
            
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения!")
        print("🔍 Убедитесь, что Django сервер запущен на порту 8000")
        print("💡 Запустите: python manage.py runserver 0.0.0.0:8000")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

def show_webhook_info():
    """Показывает информацию о настройке webhook"""
    print("\n" + "="*60)
    print("🔧 НАСТРОЙКА TELEGRAM WEBHOOK")
    print("="*60)
    print("📱 Для работы webhook нужно:")
    print("   1. Запустить Django сервер:")
    print("      python manage.py runserver 0.0.0.0:8000")
    print("   2. Получить публичный URL (ngrok, localtunnel, serveo)")
    print("   3. Настроить webhook:")
    print("      python manage.py setup_telegram_webhook --url <публичный_url>/telegram/webhook/")
    print("\n🎯 Локально можно тестировать endpoint, но Telegram не сможет до него достучаться")

if __name__ == "__main__":
    print("🚀 Тестирование локального webhook")
    print("="*60)
    
    test_local_webhook()
    show_webhook_info()
