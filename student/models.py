from django.db import models
from django.conf import settings


class UserProfile(models.Model):
    """Extended profile for students."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile'
    )
    qualification = models.CharField(max_length=100, blank=True)
    stream = models.CharField(max_length=100, blank=True)
    interests = models.JSONField(default=list, blank=True)
    skills = models.JSONField(default=list, blank=True)
    career_goals = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile: {self.user.username}"

    def get_interests_display(self):
        return ', '.join(self.interests) if self.interests else 'Not specified'

    def get_skills_display(self):
        return ', '.join(self.skills) if self.skills else 'Not specified'


class SkillProgress(models.Model):
    """Track skill completion from AI recommendations."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='skill_progress'
    )
    skill_name = models.CharField(max_length=150)
    category = models.CharField(max_length=100, blank=True)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    recommendation = models.ForeignKey(
        'ai_engine.AIRecommendation', on_delete=models.SET_NULL,
        null=True, blank=True, related_name='tracked_skills'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'skill_name']
        ordering = ['skill_name']

    def __str__(self):
        status = '✓' if self.is_completed else '○'
        return f"{status} {self.skill_name} ({self.user.username})"
