from django.urls import path
from . import views

app_name = 'aptitude'

urlpatterns = [
    path('start/', views.start_test_view, name='start'),
    path('test/', views.take_test_view, name='take_test'),
    path('test/page/<int:page>/', views.take_test_view, name='take_test_page'),
    path('submit/', views.submit_test_view, name='submit_test'),
    path('result/<int:pk>/', views.result_view, name='result'),
    path('history/', views.history_view, name='history'),
]
