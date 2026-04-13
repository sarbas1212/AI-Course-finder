from django.urls import path
from . import views

app_name = 'market_data'

urlpatterns = [
    path('careers/', views.career_list_view, name='career_list'),
]
