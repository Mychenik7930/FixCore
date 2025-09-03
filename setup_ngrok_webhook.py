#!/usr/bin/env python
"""
Скрипт для автоматической настройки webhook с ngrok
Запустите: python setup_ngrok_webhook.py
"""

import os
import subprocess
import time
import requests
import re

def check_ngrok_installed():
    """Проверяет, установлен ли ngrok"""
    try:
        result = subprocess.run(['ngrok', 'version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ ngrok найден")
            return True
        else:
            print("❌ ngrok не работает корректно")
            return False
    except FileNotFoundError:
        print("❌ ngrok не найден")
        return False

def start_ngrok():
    """Запускает ngrok в фоновом режиме"""
    print("🚀 Запуск ngrok...")
    
    try:
        # Запускаем ngrok в фоновом режиме
        process = subprocess.Popen(
            ['ngrok', 'http', '8000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Ждем немного для запуска
        time.sleep(3)
        
        # Проверяем, что процесс запущен
        if process.poll() is None:
            print("✅ ngrok запущен в фоновом режиме")
            return process
        else:
            print("❌ Ошибка запуска ngrok")
            return None
            
    except Exception as e:
        print(f"❌ Ошибка запуска ngrok: {e}")
        return None

def get_ngrok_url():
    """Получает URL от ngrok"""
    print("🔍 Получение URL от ngrok...")
    
    try:
        # Получаем информацию о туннелях
        response = requests.get('http://localhost:4040/api/tunnels', timeout=5)
        if response.status_code == 200:
            tunnels = response.json()['tunnels']
            for tunnel in tunnels:
                if tunnel['proto'] == 'https':
                    url = tunnel['public_url']
                    print(f"✅ Получен URL: {url}")
                    return url
        
        print("❌ Не удалось получить URL от ngrok")
        return None
        
    except Exception as e:
        print(f"❌ Ошибка получения URL: {e}")
        return None

def setup_webhook(ngrok_url):
    """Настраивает webhook в Django"""
    print(f"🔧 Настройка webhook в Django...")
    
    webhook_url = f"{ngrok_url}/telegram/webhook/"
    
    try:
        # Запускаем Django команду
        result = subprocess.run([
            'python', 'manage.py', 'setup_telegram_webhook',
            '--url', webhook_url
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Webhook настроен успешно!")
            print(f"📡 URL: {webhook_url}")
            return True
        else:
            print("❌ Ошибка настройки webhook")
            print(f"📝 Ошибка: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка выполнения команды: {e}")
        return False

def test_webhook(ngrok_url):
    """Тестирует webhook через ngrok"""
    print(f"🧪 Тестирование webhook через ngrok...")
    
    webhook_url = f"{ngrok_url}/telegram/webhook/"
    
    # Тестовые данные
    test_data = {
        "callback_query": {
            "id": "123456789",
            "from": {"id": 983773282, "is_bot": False, "first_name": "Admin"},
            "message": {
                "message_id": 123,
                "from": {"id": 123456789, "is_bot": True, "first_name": "FixCore Bot"},
                "chat": {"id": 983773282, "first_name": "Admin", "type": "private"},
                "date": 1693734000,
                "text": "Test message"
            },
            "chat_instance": "123456789",
            "data": "complete_2"
        }
    }
    
    try:
        response = requests.post(
            webhook_url,
            json=test_data,
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Webhook работает через ngrok!")
            return True
        else:
            print(f"❌ Webhook вернул ошибку: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка тестирования: {e}")
        return False

def main():
    """Основная функция"""
    print("🚀 Автоматическая настройка webhook с ngrok")
    print("="*60)
    
    # Проверяем ngrok
    if not check_ngrok_installed():
        print("\n📥 Установка ngrok:")
        print("1. Скачайте ngrok с https://ngrok.com/")
        print("2. Распакуйте ngrok.exe в папку проекта")
        print("3. Запустите скрипт снова")
        return
    
    # Запускаем ngrok
    ngrok_process = start_ngrok()
    if not ngrok_process:
        return
    
    try:
        # Ждем запуска ngrok
        time.sleep(5)
        
        # Получаем URL
        ngrok_url = get_ngrok_url()
        if not ngrok_url:
            print("❌ Не удалось получить URL от ngrok")
            return
        
        # Настраиваем webhook
        if setup_webhook(ngrok_url):
            # Тестируем webhook
            test_webhook(ngrok_url)
            
            print("\n🎉 Настройка завершена!")
            print(f"📱 Webhook URL: {ngrok_url}/telegram/webhook/")
            print("🎯 Теперь создайте заявку на сайте и проверьте Telegram")
            
        else:
            print("❌ Не удалось настроить webhook")
            
    finally:
        # Останавливаем ngrok
        if ngrok_process:
            print("\n🛑 Остановка ngrok...")
            ngrok_process.terminate()
            ngrok_process.wait()

if __name__ == "__main__":
    main()
