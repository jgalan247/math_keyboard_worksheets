"""
Fractions Demo Models - Simplified Phase 1
No authentication required, just demo student tracking
"""
from django.db import models
import json


class DemoStudent(models.Model):
    """Simple demo student - no authentication"""
    session_id = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=100, default="Demo Student")
    total_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)
    coins = models.IntegerField(default=0)
    streak_days = models.IntegerField(default=0)
    last_activity = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def add_points(self, points):
        """Add points and check for level up"""
        self.total_points += points
        self.coins += points // 10
        new_level = (self.total_points // 100) + 1
        leveled_up = False
        if new_level > self.level:
            self.level = new_level
            leveled_up = True
        self.save()
        return leveled_up

    def __str__(self):
        return f"{self.name} - Level {self.level} ({self.session_id})"


class FractionsWorksheet(models.Model):
    """AI-generated fractions worksheets"""
    TOPIC_CHOICES = [
        ('fractions_same_denom', 'Fractions - Same Denominator'),
        ('fractions_diff_denom', 'Fractions - Different Denominators'),
        ('fractions_mixed', 'Fractions - Mixed Numbers'),
        ('fractions_multiply', 'Fractions - Multiplication'),
        ('fractions_divide', 'Fractions - Division'),
    ]

    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]

    SIZE_CHOICES = [
        (5, '5 Questions'),
        (8, '8 Questions'),
        (10, '10 Questions'),
        (15, '15 Questions'),
    ]

    topic = models.CharField(max_length=50, choices=TOPIC_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)
    num_questions = models.IntegerField(choices=SIZE_CHOICES)
    questions_json = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    demo_student = models.ForeignKey(DemoStudent, on_delete=models.CASCADE, null=True, blank=True)

    def get_questions(self):
        """Get questions as dict"""
        if isinstance(self.questions_json, str):
            return json.loads(self.questions_json)
        return self.questions_json

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Fractions Worksheet'
        verbose_name_plural = 'Fractions Worksheets'

    def __str__(self):
        return f"{self.get_topic_display()} - {self.difficulty} ({self.num_questions} questions)"


class DemoStudentAnswer(models.Model):
    """Track demo student answers"""
    demo_student = models.ForeignKey(DemoStudent, on_delete=models.CASCADE)
    worksheet = models.ForeignKey(FractionsWorksheet, on_delete=models.CASCADE)
    question_number = models.IntegerField()
    student_answer = models.TextField()
    is_correct = models.BooleanField()
    points_earned = models.IntegerField(default=0)
    working_out = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Demo Student Answer'
        verbose_name_plural = 'Demo Student Answers'

    def __str__(self):
        status = "✓" if self.is_correct else "✗"
        return f"{status} {self.demo_student.name} - Q{self.question_number} ({self.points_earned} pts)"
