from django.urls import path
from . import views

app_name = 'admin_panel'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Management
    path('categories/', views.manage_categories_view, name='manage_categories'),
    path('questions/', views.manage_questions_view, name='manage_questions'),
    path('users/', views.users_list_view, name='users_list'),
    path('scores/', views.scores_list_view, name='scores_list'),
    path('recommendations/', views.recommendations_list_view, name='recommendations_list'),

    # AI Monitoring
    path('ai-monitoring/', views.ai_monitoring_view, name='ai_monitoring'),

    # Exports
    path('export/users/csv/', views.export_users_csv, name='export_users_csv'),
    path('export/scores/csv/', views.export_scores_csv, name='export_scores_csv'),
    path('export/report/pdf/', views.export_report_pdf, name='export_report_pdf'),
]
