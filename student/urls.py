from django.urls import path
from . import views

app_name = 'student'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/edit/', views.profile_edit_view, name='profile_edit'),
    path('skills/', views.skill_progress_view, name='skill_progress'),
    path('skills/<int:pk>/toggle/', views.toggle_skill_view, name='toggle_skill'),
]
