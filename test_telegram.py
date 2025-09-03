#!/usr/bin/env python
"""
Скрипт для тестирования Telegram уведомлений
Запустите: python test_telegram.py
"""

import os
import sys
import django

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fixcore.settings')
django.setup()

from core.telegram_service import TelegramService

def test_telegram():
    print("🔧 Тестирование Telegram уведомлений...")
    
    # Создаем экземпляр сервиса
    telegram_service = TelegramService()
    
    # Проверяем настройки
    if not telegram_service.is_configured():
        print("❌ Telegram не настроен!")
        print("📝 Добавьте в fixcore/settings.py:")
        print("   TELEGRAM_BOT_TOKEN = 'ваш_токен_бота'")
        print("   TELEGRAM_ADMIN_CHAT_ID = 'ваш_chat_id'")
        print("\n📖 Подробная инструкция в файле TELEGRAM_SETUP.md")
        return False
    
    print("✅ Telegram настроен")
    
    # Отправляем тестовое уведомление
    print("📤 Отправка тестового уведомления...")
    
    success = telegram_service.send_master_call_notification(
        name="Тестовый клиент",
        phone="+7 (900) 123-45-67",
        email="test@example.com",
        service="Тестовая услуга",
        description="Это тестовое уведомление для проверки работы Telegram бота."
    )
    
    if success:
        print("✅ Уведомление отправлено успешно!")
        print("📱 Проверьте ваш Telegram")
    else:
        print("❌ Ошибка отправки уведомления")
        print("🔍 Проверьте настройки и логи")
    
    return success

if __name__ == "__main__":
    test_telegram()
