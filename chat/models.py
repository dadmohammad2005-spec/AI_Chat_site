from django.db import models
from django.contrib.auth.models import User

class ChatMessage(models.Model):
    MESSAGE_TYPES = [
        ('user', 'User'),
        ('ai', 'AI Assistant'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_id = models.CharField(max_length=100, default='default_session')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES)
    message_content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.message_type}: {self.message_content[:50]}"