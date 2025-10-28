"""
Fractions Demo URLs
"""
from django.urls import path
from . import views

app_name = 'fractions_demo'

urlpatterns = [
    path('', views.index, name='index'),
    path('generate-worksheet/', views.generate_worksheet, name='generate_worksheet'),
    path('worksheet/<int:worksheet_id>/', views.worksheet_view, name='worksheet'),
    path('check-answer/', views.check_answer, name='check_answer'),
    path('get-tutor-help/', views.get_tutor_help, name='get_tutor_help'),
    path('progress/', views.student_progress, name='progress'),
    path('test-keyboard/', views.test_keyboard, name='test_keyboard'),
    path('test-simple/', views.test_simple, name='test_simple'),
]
