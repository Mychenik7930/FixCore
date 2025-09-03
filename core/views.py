from django.shortcuts import render
from django.http import Http404
from reviews.models import Review


def home(request):
    latest_reviews = Review.objects.all()[:3]
    return render(request, 'core/home.html', { 'latest_reviews': latest_reviews })


def works(request):
    items = [
        {
            'title': 'Ремонт компьютера. Чита',
            'img': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?q=80&w=1200&auto=format&fit=crop',
        },
        {
            'title': 'Ремонт компьютера на дому. Чита',
            'img': 'https://images.unsplash.com/photo-1518770660439-4636190af475?q=80&w=1200&auto=format&fit=crop',
        },
        {
            'title': 'Компьютерная помощь на дому. Чита',
            'img': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?q=80&w=1200&auto=format&fit=crop',
        },
        {
            'title': 'Сборка и апгрейд ПК',
            'img': 'https://images.unsplash.com/photo-1518770660439-4636190af475?q=80&w=1200&auto=format&fit=crop',
        },
        {
            'title': 'Чистка от пыли и замена термопасты',
            'img': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?q=80&w=1200&auto=format&fit=crop',
        },
        {
            'title': 'Настройка ПО и драйверов',
            'img': 'https://images.unsplash.com/photo-1518770660439-4636190af475?q=80&w=1200&auto=format&fit=crop',
        },
    ]
    return render(request, 'core/works.html', { 'items': items })


def contacts(request):
    address = '672020, Забайкальский край, г Чита, мкр. 1-Й, д. 18, кв. 35'
    phone = '+7 (900) 000-00-00'
    email = 'hello@fixcore.example'
    hours = 'Пн–Вс: 09:00–21:00'
    return render(request, 'core/contacts.html', { 'address': address, 'phone': phone, 'email': email, 'hours': hours })


def services(request):
    items = [
        { 'title': 'Компьютерный мастер', 'text': 'Диагностика, настройка, сборка и апгрейд ПК.' },
        { 'title': 'Ремонт ноутбуков', 'text': 'Замена матриц, клавиатур, чистка системы охлаждения.' },
        { 'title': 'Восстановление данных', 'text': 'Флешки, HDD/SSD, после ошибок и форматирования.' },
        { 'title': 'ИТ‑аутсорсинг', 'text': 'Поддержка офиса, настройка сети, обслуживание ПК.' },
    ]
    return render(request, 'core/services.html', { 'items': items })


def price(request):
    return render(request, 'core/price.html')


def custom_404(request, exception=None):
    """Custom 404 error page"""
    return render(request, 'core/404.html', status=404)


def demo_404(request):
    """Demo 404 page that works in DEBUG mode"""
    return render(request, 'core/404.html', status=404)
