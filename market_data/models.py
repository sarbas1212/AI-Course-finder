from django.db import models


class CareerMarketData(models.Model):
    """Static market intelligence data for careers."""
    career_name = models.CharField(max_length=150, unique=True)
    demand_score = models.PositiveIntegerField(help_text='Score from 1-100')
    average_salary = models.DecimalField(
        max_digits=12, decimal_places=2, help_text='Average salary in INR'
    )
    growth_rate = models.FloatField(help_text='Annual growth rate percentage')
    trend = models.CharField(max_length=20, choices=[
        ('RISING', 'Rising'),
        ('STABLE', 'Stable'),
        ('DECLINING', 'Declining'),
    ])
    description = models.TextField(blank=True)
    last_updated = models.DateField(auto_now=True)
    source = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ['-demand_score']
        verbose_name_plural = 'Career Market Data'

    def __str__(self):
        return f"{self.career_name} (Demand: {self.demand_score})"

    def get_trend_icon(self):
        icons = {'RISING': '📈', 'STABLE': '📊', 'DECLINING': '📉'}
        return icons.get(self.trend, '')
