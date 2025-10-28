"""
URL patterns for AI services
"""
from django.urls import path
from . import views

app_name = 'ai_services'

urlpatterns = [
    path('generate-worksheet/', views.generate_worksheet, name='generate-worksheet'),
    path('tutoring-help/', views.get_tutoring_help, name='tutoring-help'),
    path('answer-feedback/', views.get_answer_feedback, name='answer-feedback'),
    path('my-worksheets/', views.my_generated_worksheets, name='my-worksheets'),
    path('worksheet/<int:worksheet_id>/', views.worksheet_detail, name='worksheet-detail'),
]
