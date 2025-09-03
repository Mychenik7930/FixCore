from django.core.management.base import BaseCommand
from django.conf import settings
from core.telegram_service import TelegramService
import asyncio

class Command(BaseCommand):
    help = 'Настраивает webhook для Telegram бота'

    def add_arguments(self, parser):
        parser.add_argument(
            '--url',
            type=str,
            help='URL для webhook (например: https://yourdomain.com/telegram/webhook/)'
        )

    def handle(self, *args, **options):
        if not getattr(settings, 'TELEGRAM_BOT_TOKEN', None):
            self.stdout.write(
                self.style.ERROR('❌ TELEGRAM_BOT_TOKEN не настроен в settings.py')
            )
            return
        
        if not getattr(settings, 'TELEGRAM_ADMIN_CHAT_ID', None):
            self.stdout.write(
                self.style.ERROR('❌ TELEGRAM_ADMIN_CHAT_ID не настроен в settings.py')
            )
            return
        
        webhook_url = options['url']
        if not webhook_url:
            webhook_url = 'https://yourdomain.com/telegram/webhook/'
            self.stdout.write(
                self.style.WARNING(
                    f'⚠️ URL не указан, используйте --url для настройки webhook\n'
                    f'Пример: python manage.py setup_telegram_webhook --url {webhook_url}'
                )
            )
            return
        
        self.stdout.write('🔧 Настройка Telegram webhook...')
        
        try:
            # Создаем экземпляр сервиса
            telegram_service = TelegramService()
            
            if not telegram_service.is_configured():
                self.stdout.write(
                    self.style.ERROR('❌ Telegram не настроен корректно')
                )
                return
            
            # Настраиваем webhook
            success = telegram_service.setup_webhook(webhook_url)
            
            if success:
                self.stdout.write(
                    self.style.SUCCESS('✅ Webhook успешно настроен!')
                )
                self.stdout.write(f'📡 URL: {webhook_url}')
                self.stdout.write('🎯 Теперь бот может получать обновления и обрабатывать кнопки')
            else:
                self.stdout.write(
                    self.style.ERROR('❌ Ошибка настройки webhook')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Ошибка: {e}')
            )
