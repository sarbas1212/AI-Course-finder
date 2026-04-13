import uuid
from django.db import models
from django.conf import settings


class AIRecommendation(models.Model):
    """Versioned AI recommendation. Never overwrites — appends new versions."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommendations'
    )
    version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    # Linked context
    aptitude_result = models.ForeignKey(
        'aptitude.AptitudeResult', on_delete=models.SET_NULL,
        null=True, related_name='recommendations'
    )

    # AI output
    raw_response = models.TextField()
    structured_response = models.JSONField()
    confidence_score = models.FloatField(null=True, blank=True)
    model_used = models.CharField(max_length=50, default='gpt-4o-mini')
    prompt_tokens = models.PositiveIntegerField(null=True, blank=True)
    completion_tokens = models.PositiveIntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'version']

    def __str__(self):
        return f"{self.user.username} — v{self.version} ({'Active' if self.is_active else 'Archived'})"

    def get_career_paths(self):
        return self.structured_response.get('career_paths', [])

    def get_skill_gaps(self):
        return self.structured_response.get('skill_gap_analysis', [])

    def get_roadmap(self):
        return self.structured_response.get('roadmap', [])

    def get_certifications(self):
        return self.structured_response.get('certifications', [])

    def get_entrance_exams(self):
        return self.structured_response.get('entrance_exams', [])

    def get_recommended_skills(self):
        return self.structured_response.get('recommended_skills', [])

    def get_explainability(self):
        return self.structured_response.get('explainability', '')

    def get_confidence_reasoning(self):
        return self.structured_response.get('confidence_reasoning', '')


class AIRequestLog(models.Model):
    """Logs every AI API call for monitoring and debugging."""

    class Status(models.TextChoices):
        SUCCESS = 'SUCCESS', 'Success'
        FAILED = 'FAILED', 'Failed'
        TIMEOUT = 'TIMEOUT', 'Timeout'
        INVALID_JSON = 'INVALID_JSON', 'Invalid JSON'
        RETRIED = 'RETRIED', 'Retried'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, related_name='ai_logs'
    )
    request_type = models.CharField(max_length=30)
    prompt_sent = models.TextField()
    raw_response = models.TextField(blank=True)
    status = models.CharField(max_length=15, choices=Status.choices)
    error_message = models.TextField(blank=True)
    retry_count = models.PositiveIntegerField(default=0)
    latency_ms = models.PositiveIntegerField(null=True, blank=True)
    model_used = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.status}] {self.request_type} — {self.created_at:%Y-%m-%d %H:%M}"


class ChatHistory(models.Model):
    """Context-aware chatbot conversation storage."""

    class Role(models.TextChoices):
        USER = 'USER', 'User'
        ASSISTANT = 'ASSISTANT', 'Assistant'
        SYSTEM = 'SYSTEM', 'System'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chats'
    )
    session_id = models.UUIDField(default=uuid.uuid4, db_index=True)
    role = models.CharField(max_length=10, choices=Role.choices)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role}] {self.message[:50]}..."
