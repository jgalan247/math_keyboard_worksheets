"""
Questions models - integrates with existing worksheet JSON system
"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class StudentAttempt(models.Model):
    """
    Track student attempts at questions
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attempts')
    worksheet_id = models.CharField(max_length=255)  # Matches worksheet JSON filename
    question_index = models.IntegerField()
    student_answer = models.TextField()
    student_answer_latex = models.TextField()
    is_correct = models.BooleanField()
    ai_feedback = models.TextField(blank=True)  # Premium tier only
    attempt_number = models.IntegerField(default=1)
    time_spent_seconds = models.IntegerField(default=0)
    points_earned = models.IntegerField(default=0)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'student_attempts'
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user.username} - {self.worksheet_id}[{self.question_index}]"
