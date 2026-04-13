from django.db import models
from django.conf import settings


class AptitudeCategory(models.Model):
    """Category for aptitude questions (e.g., Logical Reasoning, Verbal)."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    weight = models.FloatField(default=1.0, help_text='Category weight in score calculation')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Aptitude Categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Question(models.Model):
    """MCQ question linked to an aptitude category."""

    class Difficulty(models.TextChoices):
        EASY = 'EASY', 'Easy'
        MEDIUM = 'MEDIUM', 'Medium'
        HARD = 'HARD', 'Hard'

    category = models.ForeignKey(
        AptitudeCategory, on_delete=models.CASCADE, related_name='questions'
    )
    text = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    correct_option = models.CharField(max_length=1, choices=[
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')
    ])
    difficulty = models.CharField(
        max_length=6, choices=Difficulty.choices, default=Difficulty.MEDIUM
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['category', 'id']

    def __str__(self):
        return f"[{self.category.name}] {self.text[:60]}..."


class AptitudeResult(models.Model):
    """One row per test attempt. Supports retakes and history comparison."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='aptitude_results'
    )
    attempt_number = models.PositiveIntegerField(default=1)
    total_score = models.FloatField(help_text='Weighted percentage score')
    category_scores = models.JSONField(default=dict)
    total_questions = models.PositiveIntegerField()
    correct_answers = models.PositiveIntegerField()
    time_taken_seconds = models.PositiveIntegerField(null=True, blank=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-completed_at']
        unique_together = ['user', 'attempt_number']

    def __str__(self):
        return f"{self.user.username} — Attempt {self.attempt_number} — {self.total_score:.1f}%"

    @property
    def percentage(self):
        return round(self.total_score, 1)


class UserAnswer(models.Model):
    """Individual answer per question per test attempt."""
    result = models.ForeignKey(
        AptitudeResult, on_delete=models.CASCADE, related_name='answers'
    )
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.CharField(max_length=1, choices=[
        ('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')
    ])
    is_correct = models.BooleanField()

    class Meta:
        unique_together = ['result', 'question']

    def __str__(self):
        status = '✓' if self.is_correct else '✗'
        return f"{status} Q{self.question.id}"
