# backend/chat_service/app/data_models.py

from pydantic import BaseModel
from typing import List, Optional


class ChatMessage(BaseModel):
    role: str
    content: str


class Prompt(BaseModel):
    session_id: str
    user_query: str
    history: List[ChatMessage]

    # NEW: passed from Streamlit so Gemini can auto-use user info
    user_name: Optional[str] = None
    user_mobile: Optional[str] = None
