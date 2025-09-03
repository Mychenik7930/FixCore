from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.http import HttpRequest, HttpResponse, JsonResponse
from .models import Profile, ServiceRequest
from core.telegram_service import TelegramService


def register_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        if not username or not password:
            if 'application/json' in request.headers.get('Accept', ''):
                return JsonResponse({'ok': False, 'error': 'Укажите логин и пароль'}, status=400)
            return render(request, 'accounts/auth_modal.html', { 'error': 'Укажите логин и пароль', 'mode': 'register' })
        if User.objects.filter(username=username).exists():
            if 'application/json' in request.headers.get('Accept', ''):
                return JsonResponse({'ok': False, 'error': 'Логин занят'}, status=400)
            return render(request, 'accounts/auth_modal.html', { 'error': 'Логин занят', 'mode': 'register' })
        user = User.objects.create_user(username=username, password=password, email=email)
        Profile.objects.create(user=user, phone=phone)
        login(request, user)
        if 'application/json' in request.headers.get('Accept', ''):
            return JsonResponse({'ok': True, 'redirect': '/accounts/profile/'})
        return redirect('profile')
    return render(request, 'accounts/auth_modal.html', { 'mode': 'register' })


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is None:
            if 'application/json' in request.headers.get('Accept', ''):
                return JsonResponse({'ok': False, 'error': 'Неверные данные'}, status=400)
            return render(request, 'accounts/auth_modal.html', { 'error': 'Неверные данные', 'mode': 'login' })
        login(request, user)
        if 'application/json' in request.headers.get('Accept', ''):
            return JsonResponse({'ok': True, 'redirect': '/accounts/profile/'})
        return redirect('profile')
    return render(request, 'accounts/auth_modal.html', { 'mode': 'login' })


def logout_view(request: HttpRequest) -> HttpResponse:
    logout(request)
    return redirect('home')


@login_required
def profile_view(request: HttpRequest) -> HttpResponse:
    service_requests = ServiceRequest.objects.filter(user=request.user)
    return render(request, 'accounts/profile.html', {'service_requests': service_requests})


@login_required
def profile_edit_view(request: HttpRequest) -> HttpResponse:
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        request.user.email = request.POST.get('email', '').strip()
        profile.phone = request.POST.get('phone', '').strip()
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        request.user.save()
        profile.save()
        return redirect('profile')
    return render(request, 'accounts/profile_edit.html', { 'profile': profile })


@login_required
def create_service_request(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        phone = request.POST.get('phone', '').strip()
        email = request.POST.get('email', '').strip()
        service = request.POST.get('service', '').strip()
        description = request.POST.get('description', '').strip()
        
        if not name or not phone or not service or not description:
            return JsonResponse({'ok': False, 'error': 'Заполните все обязательные поля'}, status=400)
        
        # Create service request
        service_names = {
            'diagnostic': 'Диагностика',
            'repair': 'Ремонт компьютера',
            'laptop': 'Ремонт ноутбука',
            'tablet': 'Ремонт планшета',
            'windows': 'Установка Windows',
            'virus': 'Удаление вирусов',
            'data': 'Восстановление данных',
            'upgrade': 'Апгрейд',
            'other': 'Другое'
        }
        
        title = service_names.get(service, service)
        full_description = f"Контакт: {name}, тел: {phone}"
        if email:
            full_description += f", email: {email}"
        full_description += f"\n\nОписание: {description}"
        
        # Создаем заявку
        service_request = ServiceRequest.objects.create(
            user=request.user,
            title=title,
            description=full_description
        )
        
        # Отправляем уведомление в Telegram
        telegram_service = TelegramService()
        telegram_sent = telegram_service.send_master_call_notification(
            name=name,
            phone=phone,
            email=email,
            service=title,
            description=description,
            request_id=service_request.id
        )
        
        response_data = {
            'ok': True, 
            'message': 'Заявка создана'
        }
        
        if telegram_sent:
            response_data['telegram_sent'] = True
        else:
            response_data['telegram_sent'] = False
            response_data['telegram_note'] = 'Уведомление в Telegram не отправлено (не настроено)'
        
        return JsonResponse(response_data)
    
    return JsonResponse({'ok': False, 'error': 'Неверный метод'}, status=405)

