"""
URL patterns for payments app
"""
from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('create-subscription/', views.create_subscription, name='create-subscription'),
    path('cancel-subscription/', views.cancel_subscription, name='cancel-subscription'),
    path('subscription-status/', views.subscription_status, name='subscription-status'),
    path('citypay/webhook/', views.citypay_webhook, name='citypay-webhook'),
]
