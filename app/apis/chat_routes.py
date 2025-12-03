# backend/chat_service/app/apis/chat_routes.py

from fastapi import APIRouter
from backend.chat_service.app.data_models import Prompt
from backend.chat_service.app.gemini.gemini_tools import GeminiTools

chat_router = APIRouter()
tools = GeminiTools()


@chat_router.post("/chat-get-prompt-from-ui")
async def chat_with_agent(prompt_data: Prompt):
    try:
        prompt = prompt_data.user_query
        history = prompt_data.history or []

        # Build login context block for Gemini
        login_meta = ""
        if getattr(prompt_data, "user_name", None) or getattr(prompt_data, "user_mobile", None):
            login_meta = (
                f"[LOGGED_IN_USER] Name: {prompt_data.user_name or ''} | "
                f"Mobile: {prompt_data.user_mobile or ''}\n"
            )

        enriched_prompt = f"{login_meta}{prompt}"

        agent_output = tools.pick_right_tool(enriched_prompt, history)

        if isinstance(agent_output, dict) and "response" in agent_output:
            return {"response": agent_output["response"]}

        return {"response": str(agent_output)}

    except Exception as e:
        return {"response": f"❌ Backend error: {e}"}
