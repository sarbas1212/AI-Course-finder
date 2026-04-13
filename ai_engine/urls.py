from django.urls import path
from . import views

app_name = 'ai_engine'

urlpatterns = [
    # Recommendations
    path('generate/', views.generate_recommendation_view, name='generate'),
    path('recommendation/<uuid:pk>/', views.recommendation_detail_view, name='recommendation_detail'),
    path('recommendations/', views.recommendation_history_view, name='recommendations'),
    path('roadmap/', views.roadmap_view, name='roadmap'),

    # Chatbot
    path('chatbot/', views.chatbot_view, name='chatbot'),
    path('chatbot/new/', views.chatbot_new_session_view, name='chatbot_new'),
    path('chatbot/send/', views.chatbot_send_view, name='chatbot_send'),
]
