from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import ChatMessage
import json
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    # Automatically get the latest available model
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods and 'flash' in m.name:
            LATEST_MODEL = m.name
            break
        elif 'generateContent' in m.supported_generation_methods and 'pro' in m.name:
            LATEST_MODEL = m.name
    print(f"✅ Using model: {LATEST_MODEL}")
else:
    print("❌ GEMINI_API_KEY not found")

def index(request):
    return render(request, 'chat/index.html')

@csrf_exempt
@require_http_methods(["POST"])
def send_message(request):
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '')
        
        if not user_message:
            return JsonResponse({'error': 'Message empty hai'}, status=400)
        
        if not request.session.session_key:
            request.session.create()
        
        # Save user message
        ChatMessage.objects.create(
            session_id=request.session.session_key,
            message_type='user',
            message_content=user_message
        )
        
        # Get AI response
        ai_response = get_ai_response(user_message)
        
        # Save AI response
        ChatMessage.objects.create(
            session_id=request.session.session_key,
            message_type='ai',
            message_content=ai_response
        )
        
        return JsonResponse({
            'success': True,
            'ai_response': ai_response
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def get_ai_response(prompt):
    """Latest Gemini model se response"""
    
    if not GEMINI_API_KEY:
        return "🔑 API key nahi mili. .env file check karo."
    
    try:
        # Latest model use karo
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Response generate karo
        response = model.generate_content(prompt)
        
        if response and response.text:
            return response.text
        else:
            return "Maafi, main samajh nahi paya. Kya aap dobara pooch sakte hain?"
            
    except Exception as e:
        error = str(e)
        
        if "API_KEY_INVALID" in error:
            return "❌ API key invalid hai. Nayi key lo: https://aistudio.google.com/app/apikey"
        elif "quota" in error.lower():
            return "⚠️ Aaj ki free limit khatam. Kal try karo."
        else:
            # Fallback: Simple response
            return get_fallback_response(prompt)

def get_fallback_response(prompt):
    """Emergency responses"""
    prompt_lower = prompt.lower()
    
    if any(word in prompt_lower for word in ['salam', 'hello', 'hi']):
        return "Wa Alaikum Assalam! 🌙 Main aap ki madad ke liye yahan hun. Koi sawal poochiye!"
    elif 'python' in prompt_lower:
        return "Python ek powerful programming language hai! 🐍 Web development, AI, Data Science ke liye best hai."
    elif 'joke' in prompt_lower:
        return "😂 Mazak: Student: Sir, mujhe neend aa rahi hai! Teacher: To class mein kya kar rahe ho? Student: Aapko dekhne aaya tha!"
    elif 'bye' in prompt_lower or 'khuda' in prompt_lower:
        return "Khuda Hafiz! 🤝 Achha laga baat karke. Dobara aayein!"
    else:
        return f"🤔 Aap ne poocha: '{prompt}'\n\nMain iska jawab dunga. Thoda sabr karein..."

@require_http_methods(["GET"])
def get_chat_history(request):
    if not request.session.session_key:
        request.session.create()
    
    messages = ChatMessage.objects.filter(
        session_id=request.session.session_key
    ).order_by('created_at')[:50]
    
    history = []
    for msg in messages:
        history.append({
            'type': msg.message_type,
            'content': msg.message_content,
            'timestamp': msg.created_at.isoformat()
        })
    
    return JsonResponse({'history': history})

@require_http_methods(["POST"])
def clear_chat(request):
    if request.session.session_key:
        ChatMessage.objects.filter(session_id=request.session.session_key).delete()
    return JsonResponse({'success': True})