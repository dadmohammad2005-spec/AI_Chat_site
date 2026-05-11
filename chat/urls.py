from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.index, name='index'),
    path('api/send-message/', views.send_message, name='send_message'),
    path('api/chat-history/', views.get_chat_history, name='chat_history'),
    path('api/clear-chat/', views.clear_chat, name='clear_chat'),
]