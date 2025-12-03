# backend/chat_service/app/gemini/gemini_llm.py

from backend.chat_service.app.core.clients import genai_client
from backend.chat_service.app.core.config import gemini_api_key, gemini_model


class GeminiLLM:
    def __init__(self):
        if not gemini_api_key:
            raise ValueError("❌ GEMINI_API_KEY not loaded. Check backend/.env")

        self.client = genai_client
        self.model_id = gemini_model or "gemini-2.0-flash"

    # -----------------------------------------------------------
    # SIMPLE RESPONSE (used for rewriting API output)
    # -----------------------------------------------------------
    def generate_response(self, prompt: str) -> str:
        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=[
                    {
                        "role": "user",
                        "parts": [{"text": prompt}]
                    }
                ]
            )
            return response.text

        except Exception as e:
            return f"❌ Gemini API Error: {e}"

    # -----------------------------------------------------------
    # STREAM RESPONSE (normal Gemini chatbot usage)
    # -----------------------------------------------------------
    def stream_response(self, prompt: str):
        try:
            stream = self.client.models.generate_content_stream(
                model=self.model_id,
                contents=[
                    {
                        "role": "user",
                        "parts": [{"text": prompt}]
                    }
                ]
            )

            for chunk in stream:
                if hasattr(chunk, "text") and chunk.text:
                    yield chunk.text

        except Exception as e:
            yield f"❌ Streaming Error: {e}"
