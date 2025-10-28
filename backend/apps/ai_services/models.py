"""
Models for AI services tracking
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class AIInteraction(models.Model):
    """
    Track all AI interactions for billing and analytics
    """
    INTERACTION_TYPES = [
        ('worksheet_generation', 'Worksheet Generation'),
        ('tutoring', 'Tutoring Help'),
        ('feedback', 'Answer Feedback'),
        ('personalized_practice', 'Personalized Practice'),
        ('corbett_parsing', 'Corbett Maths Parsing'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_interactions')
    interaction_type = models.CharField(max_length=50, choices=INTERACTION_TYPES)
    request_data = models.JSONField(default=dict)
    response_data = models.JSONField(default=dict)
    tokens_used = models.IntegerField(default=0)
    cost_estimate = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_interactions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.interaction_type} - {self.created_at}"


class GeneratedWorksheet(models.Model):
    """
    Store AI-generated worksheets for reuse
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='generated_worksheets')
    title = models.CharField(max_length=255)
    topic = models.CharField(max_length=100)
    subtopic = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=50)
    questions_data = models.JSONField()  # Store the full questions array
    num_questions = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'generated_worksheets'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.user.username}"
