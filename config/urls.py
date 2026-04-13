"""
Root URL configuration for AI Career Guidance System.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView

urlpatterns = [
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('django-admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('student/', include('student.urls')),
    path('aptitude/', include('aptitude.urls')),
    path('ai/', include('ai_engine.urls')),
    path('market/', include('market_data.urls')),
    path('admin-panel/', include('admin_panel.urls')),
]
