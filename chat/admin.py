from django.contrib import admin
from .models import ChatMessage

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('message_type', 'get_short_message', 'created_at')
    list_filter = ('message_type', 'created_at')
    
    def get_short_message(self, obj):
        return obj.message_content[:50] + "..."
    get_short_message.short_description = 'Message'