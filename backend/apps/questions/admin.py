"""
Admin interface for questions app
"""
from django.contrib import admin
from .models import StudentAttempt


@admin.register(StudentAttempt)
class StudentAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'worksheet_id', 'question_index', 'is_correct', 'points_earned', 'timestamp']
    list_filter = ['is_correct', 'timestamp']
    search_fields = ['user__username', 'worksheet_id']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
