"""
URL patterns for questions app
"""
from django.urls import path
from . import views

app_name = 'questions'

urlpatterns = [
    path('submit-answer/', views.submit_answer, name='submit-answer'),
    path('stats/', views.user_stats, name='stats'),
]
