"""
Admin interface for AI services
"""
from django.contrib import admin
from .models import AIInteraction, GeneratedWorksheet


@admin.register(AIInteraction)
class AIInteractionAdmin(admin.ModelAdmin):
    list_display = ['user', 'interaction_type', 'success', 'tokens_used', 'cost_estimate', 'created_at']
    list_filter = ['interaction_type', 'success', 'created_at']
    search_fields = ['user__username']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(GeneratedWorksheet)
class GeneratedWorksheetAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'topic', 'subtopic', 'num_questions', 'created_at']
    list_filter = ['topic', 'difficulty', 'created_at']
    search_fields = ['title', 'user__username', 'topic']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
