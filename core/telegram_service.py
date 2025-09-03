import asyncio
import logging
from django.conf import settings
from django.urls import reverse
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError

logger = logging.getLogger(__name__)

class TelegramService:
    def __init__(self):
        self.bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', None)
        self.admin_chat_id = getattr(settings, 'TELEGRAM_ADMIN_CHAT_ID', None)
        self.bot = None
        
        if self.bot_token:
            self.bot = Bot(token=self.bot_token)
    
    def is_configured(self):
        """Проверяет, настроен ли Telegram бот"""
        return bool(self.bot_token and self.admin_chat_id)
    
    async def send_message_async(self, message):
        """Асинхронная отправка сообщения"""
        if not self.is_configured():
            logger.warning("Telegram не настроен. Пропускаем отправку уведомления.")
            return False
        
        try:
            await self.bot.send_message(
                chat_id=self.admin_chat_id,
                text=message,
                parse_mode='HTML'
            )
            logger.info("Уведомление в Telegram отправлено успешно")
            return True
        except TelegramError as e:
            logger.error(f"Ошибка отправки в Telegram: {e}")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка при отправке в Telegram: {e}")
            return False
    
    def send_message(self, message):
        """Синхронная отправка сообщения"""
        if not self.is_configured():
            return False
        
        try:
            # Запускаем асинхронную функцию в новом event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(self.send_message_async(message))
                return result
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"Ошибка при создании event loop для Telegram: {e}")
            return False
    
    def send_master_call_notification(self, name, phone, email, service, description, request_id):
        """Отправляет уведомление о вызове мастера с кнопками управления"""
        if not self.is_configured():
            return False
        
        message = f"""
🔧 <b>Новый вызов мастера!</b>

🆔 <b>ID заявки:</b> #{request_id}
👤 <b>Клиент:</b> {name}
📞 <b>Телефон:</b> {phone}
📧 <b>Email:</b> {email if email else 'Не указан'}
🛠️ <b>Услуга:</b> {service}
📝 <b>Описание:</b>
{description}

⏰ <b>Время:</b> {self._get_current_time()}
        """.strip()
        
        # Создаем интерактивные кнопки для управления заявкой
        keyboard = [
            [
                InlineKeyboardButton("✅ Выполнено", callback_data=f"complete_{request_id}"),
                InlineKeyboardButton("❌ Отклонено", callback_data=f"reject_{request_id}")
            ],
            [
                InlineKeyboardButton("⏳ В работе", callback_data=f"progress_{request_id}"),
                InlineKeyboardButton("📝 Добавить заметку", callback_data=f"note_{request_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        return self.send_message_with_keyboard(message, reply_markup)
    
    def send_message_with_keyboard(self, message, reply_markup):
        """Отправляет сообщение с интерактивной клавиатурой"""
        if not self.is_configured():
            return False
        
        try:
            # Запускаем асинхронную функцию в новом event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(self.send_message_with_keyboard_async(message, reply_markup))
                return result
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"Ошибка при создании event loop для Telegram: {e}")
            return False
    
    async def send_message_with_keyboard_async(self, message, reply_markup):
        """Асинхронная отправка сообщения с клавиатурой"""
        if not self.is_configured():
            logger.warning("Telegram не настроен. Пропускаем отправку уведомления.")
            return False
        
        try:
            await self.bot.send_message(
                chat_id=self.admin_chat_id,
                text=message,
                parse_mode='HTML',
                reply_markup=reply_markup
            )
            logger.info("Уведомление в Telegram с клавиатурой отправлено успешно")
            return True
        except TelegramError as e:
            logger.error(f"Ошибка отправки в Telegram: {e}")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка при отправке в Telegram: {e}")
            return False
    
    def update_request_status(self, request_id, new_status, admin_note=""):
        """Обновляет статус заявки"""
        if not self.is_configured():
            return False
        
        try:
            from accounts.models import ServiceRequest
            
            # Получаем заявку
            service_request = ServiceRequest.objects.get(id=request_id)
            old_status = service_request.status
            
            # Обновляем статус
            status_mapping = {
                'complete': 'completed',
                'reject': 'rejected',
                'progress': 'in_progress'
            }
            
            if new_status in status_mapping:
                service_request.status = status_mapping[new_status]
                if admin_note:
                    service_request.admin_notes = admin_note
                service_request.save()
                
                # Отправляем уведомление об изменении статуса
                status_names = {
                    'complete': '✅ Выполнено',
                    'reject': '❌ Отклонено',
                    'progress': '⏳ В работе'
                }
                
                message = f"""
🔄 <b>Статус заявки обновлен!</b>

🆔 <b>ID заявки:</b> #{request_id}
👤 <b>Клиент:</b> {service_request.user.username if service_request.user.username else 'Не указан'}
🛠️ <b>Услуга:</b> {service_request.title}
📊 <b>Статус:</b> {old_status} -> {status_names[new_status]}
⏰ <b>Время обновления:</b> {self._get_current_time()}
                """.strip()
                
                if admin_note:
                    message += f"\n\n📝 <b>Заметка администратора:</b>\n{admin_note}"
                
                # Отправляем уведомление об изменении статуса
                try:
                    # Создаем новый event loop для отправки
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        result = loop.run_until_complete(self.send_message_async(message))
                        return result
                    finally:
                        loop.close()
                except Exception as e:
                    logger.error(f"Ошибка при отправке уведомления об изменении статуса: {e}")
                    return False
            
            return False
            
        except ServiceRequest.DoesNotExist:
            logger.error(f"Заявка с ID {request_id} не найдена")
            return False
        except Exception as e:
            logger.error(f"Ошибка при обновлении статуса заявки: {e}")
            return False
    
    def update_request_status_simple(self, request_id, new_status, admin_note=""):
        """Простое обновление статуса заявки без отправки уведомления (для тестирования)"""
        try:
            from accounts.models import ServiceRequest
            
            # Получаем заявку
            service_request = ServiceRequest.objects.get(id=request_id)
            old_status = service_request.status
            
            # Обновляем статус
            status_mapping = {
                'complete': 'completed',
                'reject': 'rejected',
                'progress': 'in_progress'
            }
            
            if new_status in status_mapping:
                service_request.status = status_mapping[new_status]
                if admin_note:
                    service_request.admin_notes = admin_note
                service_request.save()
                
                logger.info(f"Статус заявки {request_id} изменен: {old_status} -> {service_request.status}")
                return True
            
            return False
            
        except ServiceRequest.DoesNotExist:
            logger.error(f"Заявка с ID {request_id} не найдена")
            return False
        except Exception as e:
            logger.error(f"Ошибка при обновлении статуса заявки: {e}")
            return False
    
    def setup_webhook(self, webhook_url):
        """Настраивает webhook для бота"""
        if not self.is_configured():
            return False
        
        try:
            # Запускаем асинхронную функцию в новом event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                result = loop.run_until_complete(self.setup_webhook_async(webhook_url))
                return result
            finally:
                loop.close()
        except Exception as e:
            logger.error(f"Ошибка при создании event loop для webhook: {e}")
            return False
    
    async def setup_webhook_async(self, webhook_url):
        """Асинхронная настройка webhook"""
        if not self.is_configured():
            logger.warning("Telegram не настроен. Пропускаем настройку webhook.")
            return False
        
        try:
            # Устанавливаем webhook
            await self.bot.set_webhook(url=webhook_url)
            logger.info(f"Webhook успешно настроен: {webhook_url}")
            return True
        except TelegramError as e:
            logger.error(f"Ошибка настройки webhook: {e}")
            return False
        except Exception as e:
            logger.error(f"Неожиданная ошибка при настройке webhook: {e}")
            return False
    
    def _get_current_time(self):
        """Возвращает текущее время в формате для Telegram"""
        from datetime import datetime
        return datetime.now().strftime("%d.%m.%Y %H:%M")
