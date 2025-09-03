import json
import logging
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .telegram_service import TelegramService

logger = logging.getLogger(__name__)

@csrf_exempt
@require_POST
def telegram_webhook(request):
    """Webhook для обработки callback'ов от Telegram бота"""
    try:
        # Получаем данные от Telegram
        data = json.loads(request.body.decode('utf-8'))
        
        # Проверяем, что это callback query
        if 'callback_query' not in data:
            return HttpResponse('OK')
        
        callback_query = data['callback_query']
        callback_data = callback_query.get('data', '')
        message = callback_query.get('message', {})
        chat_id = message.get('chat', {}).get('id')
        
        # Проверяем, что сообщение пришло от администратора
        telegram_service = TelegramService()
        if not telegram_service.is_configured():
            logger.error("Telegram не настроен")
            return HttpResponse('OK')
        
        admin_chat_id = telegram_service.admin_chat_id
        if str(chat_id) != str(admin_chat_id):
            logger.warning(f"Попытка доступа от неавторизованного чата: {chat_id}")
            return HttpResponse('OK')
        
        # Обрабатываем callback data
        if callback_data.startswith('complete_'):
            request_id = callback_data.split('_')[1]
            success = telegram_service.update_request_status(request_id, 'complete')
            if success:
                logger.info(f"Статус заявки {request_id} изменен на 'completed'")
            else:
                logger.error(f"Ошибка при изменении статуса заявки {request_id}")
        
        elif callback_data.startswith('reject_'):
            request_id = callback_data.split('_')[1]
            success = telegram_service.update_request_status(request_id, 'reject')
            if success:
                logger.info(f"Статус заявки {request_id} изменен на 'rejected'")
            else:
                logger.error(f"Ошибка при изменении статуса заявки {request_id}")
        
        elif callback_data.startswith('progress_'):
            request_id = callback_data.split('_')[1]
            success = telegram_service.update_request_status(request_id, 'progress')
            if success:
                logger.info(f"Статус заявки {request_id} изменен на 'in_progress'")
            else:
                logger.error(f"Ошибка при изменении статуса заявки {request_id}")
        
        elif callback_data.startswith('note_'):
            request_id = callback_data.split('_')[1]
            # Для заметок нужно будет реализовать диалог
            logger.info(f"Запрос на добавление заметки для заявки {request_id}")
        
        # Отвечаем Telegram, что callback обработан
        return HttpResponse('OK')
        
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка декодирования JSON: {e}")
        return HttpResponse('OK')
    except Exception as e:
        logger.error(f"Ошибка обработки webhook: {e}")
        return HttpResponse('OK')
