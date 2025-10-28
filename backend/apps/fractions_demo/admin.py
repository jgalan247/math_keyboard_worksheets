"""
Fractions Demo Admin Configuration
"""
from django.contrib import admin
from .models import DemoStudent, FractionsWorksheet, DemoStudentAnswer


@admin.register(DemoStudent)
class DemoStudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'session_id', 'level', 'total_points', 'coins', 'last_activity')
    list_filter = ('level', 'created_at')
    search_fields = ('name', 'session_id')
    readonly_fields = ('session_id', 'created_at', 'last_activity')
    ordering = ('-total_points',)


@admin.register(FractionsWorksheet)
class FractionsWorksheetAdmin(admin.ModelAdmin):
    list_display = ('get_topic_display', 'difficulty', 'num_questions', 'demo_student', 'created_at')
    list_filter = ('topic', 'difficulty', 'created_at')
    search_fields = ('topic',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    def get_topic_display(self, obj):
        return obj.get_topic_display()
    get_topic_display.short_description = 'Topic'


@admin.register(DemoStudentAnswer)
class DemoStudentAnswerAdmin(admin.ModelAdmin):
    list_display = ('demo_student', 'worksheet_topic', 'question_number', 'is_correct', 'points_earned', 'timestamp')
    list_filter = ('is_correct', 'timestamp')
    search_fields = ('demo_student__name', 'demo_student__session_id')
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp',)

    def worksheet_topic(self, obj):
        return obj.worksheet.get_topic_display()
    worksheet_topic.short_description = 'Worksheet'
