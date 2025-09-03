from django.urls import path
from . import views
from . import telegram_webhook


urlpatterns = [
    path('', views.home, name='home'),
    path('price/', views.price, name='price'),
    path('works/', views.works, name='works'),
    path('contacts/', views.contacts, name='contacts'),
    path('services/', views.services, name='services'),
    # Demo 404 page (works in DEBUG mode)
    path('demo-404/', views.demo_404, name='demo_404'),
    path('telegram/webhook/', telegram_webhook.telegram_webhook, name='telegram_webhook'),
]

