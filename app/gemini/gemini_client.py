from google import genai
from backend.chat_service.app.core.config import (
    gemini_flash_test,
    gemini_model_name_flash_test
)

# ----------------------------
# Validate API Key
# ----------------------------
if not gemini_flash_test:
    raise ValueError("❌ GEMINI_API_KEY not found. Please check your .env file.")

# ----------------------------
# Initialize Gemini Client
# ----------------------------
client = genai.Client(api_key=gemini_flash_test)

# Default model if not provided
model_name = gemini_model_name_flash_test or "gemini-1.5-flash"

