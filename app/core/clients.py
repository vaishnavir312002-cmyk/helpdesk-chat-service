# backend/chat_service/app/core/clients.py

from google import genai
from backend.chat_service.app.core.config import gemini_api_key, gemini_model

if not gemini_api_key:
    raise ValueError("❌ GEMINI_API_KEY missing — check .env file")

genai_client = genai.Client(api_key=gemini_api_key)
