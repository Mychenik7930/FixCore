#!/usr/bin/env python
"""
Скрипт для тестирования управления заявками через Telegram
Запустите: python test_telegram_management.py
"""

import os
import sys
import django

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'fixcore.settings')
django.setup()

from core.telegram_service import TelegramService
from accounts.models import ServiceRequest, User

def test_telegram_management():
    print("🔧 Тестирование управления заявками через Telegram...")
    
    # Создаем экземпляр сервиса
    telegram_service = TelegramService()
    
    # Проверяем настройки
    if not telegram_service.is_configured():
        print("❌ Telegram не настроен!")
        print("📝 Добавьте в fixcore/settings.py:")
        print("   TELEGRAM_BOT_TOKEN = 'ваш_токен_бота'")
        print("   TELEGRAM_ADMIN_CHAT_ID = 'ваш_chat_id'")
        print("\n📖 Подробная инструкция в файле TELEGRAM_WEBHOOK_SETUP.md")
        return False
    
    print("✅ Telegram настроен")
    
    # Проверяем, есть ли заявки в базе данных
    try:
        # Получаем первую заявку для тестирования
        service_request = ServiceRequest.objects.first()
        
        if not service_request:
            print("⚠️ В базе данных нет заявок для тестирования")
            print("📝 Создайте заявку через сайт и попробуйте снова")
            return False
        
        print(f"📋 Найдена заявка #{service_request.id}")
        print(f"👤 Клиент: {service_request.user.username if service_request.user.username else 'Не указан'}")
        print(f"🛠️ Услуга: {service_request.title}")
        print(f"📊 Текущий статус: {service_request.status}")
        
        # Тестируем отправку уведомления с кнопками управления
        print("\n📤 Отправка уведомления с кнопками управления...")
        
        success = telegram_service.send_master_call_notification(
            name=service_request.user.username or "Тестовый клиент",
            phone="+7 (900) 123-45-67",
            email="test@example.com",
            service=service_request.title,
            description="Это тестовое уведомление для проверки кнопок управления.",
            request_id=service_request.id
        )
        
        if success:
            print("✅ Уведомление с кнопками отправлено успешно!")
            print("📱 Проверьте ваш Telegram")
            print("\n🎯 Теперь вы можете:")
            print("   - Нажать на кнопки для изменения статуса")
            print("   - Проверить обновление в базе данных")
            print("   - Получить уведомление об изменении")
        else:
            print("❌ Ошибка отправки уведомления")
            print("🔍 Проверьте настройки и логи")
        
        # Тестируем обновление статуса
        print("\n🔄 Тестирование обновления статуса...")
        
        old_status = service_request.status
        new_status = 'complete'
        
        # Используем простой метод для тестирования
        success = telegram_service.update_request_status_simple(
            service_request.id, 
            new_status, 
            "Тестовая заметка администратора"
        )
        
        if success:
            print("✅ Статус заявки обновлен успешно!")
            
            # Обновляем объект из базы данных
            service_request.refresh_from_db()
            print(f"📊 Статус изменен: {old_status} → {service_request.status}")
            
            if service_request.admin_notes:
                print(f"📝 Заметка администратора: {service_request.admin_notes}")
        else:
            print("❌ Ошибка обновления статуса")
            print("🔍 Проверьте логи и настройки")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка тестирования: {e}")
        return False

def show_webhook_info():
    print("\n" + "="*60)
    print("🔧 ИНФОРМАЦИЯ О WEBHOOK")
    print("="*60)
    print("📱 Для полной работы управления через Telegram нужно:")
    print("   1. Настроить webhook на продакшн сервере с HTTPS")
    print("   2. Использовать команду:")
    print("      python manage.py setup_telegram_webhook --url https://yourdomain.com/telegram/webhook/")
    print("   3. Убедиться, что сервер доступен из интернета")
    print("\n📖 Подробная инструкция в файле TELEGRAM_WEBHOOK_SETUP.md")
    print("🎯 Локально можно тестировать отправку уведомлений и обновление статусов")

if __name__ == "__main__":
    print("🚀 Тестирование Telegram управления заявками")
    print("="*60)
    
    success = test_telegram_management()
    
    if success:
        print("\n✅ Тестирование завершено успешно!")
    else:
        print("\n❌ Тестирование завершено с ошибками")
    
    show_webhook_info()
